from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
import re
import subprocess
from typing import Callable, Sequence

from engine.control.governance.genesis import GitResult
from engine.control.governance.mutation import (
    MutationFinding,
    adr_editorial_ids,
    is_governed_document_path,
    parse_versioned_document,
    validate_document_mutation,
)

GitRunner = Callable[[Sequence[str]], GitResult]

# GDC-005 section 3: a per-artifact rule lives in its schema or its domain validator.
_RULE_SCHEMA_RE = re.compile(r"^schemas/([a-z]+)\.schema\.json$")
_RULE_VALIDATOR_RE = re.compile(
    r"^engine/control/validators/domains/([a-z]+)_validator\.py$"
)
_SEMANTIC_HEADING_RE = re.compile(
    r"^(#{2,6})\s+(?:\d+(?:\.\d+)*\.?\s+)?Semantic Definitions\s*$"
)
_HEADING_RE = re.compile(r"^(#{1,6})\s")
RULE_SEMANTICS_UNCHANGED = "Rule-Semantics: unchanged"
QUALITATIVE_GOVERNANCE = (
    "governance/GDC-002-quality-rubric.md",
    "templates/review-score-sheet.md",
)


@dataclass(frozen=True, slots=True)
class CommittedMutationReport:
    base_ref: str
    merge_base: str | None
    head_ref: str
    checked_mutations: int
    findings: tuple[MutationFinding, ...]

    @property
    def ok(self) -> bool:
        return not self.findings


def _default_git_runner(repo_root: Path) -> GitRunner:
    def run(args: Sequence[str]) -> GitResult:
        result = subprocess.run(
            ["git", "-C", str(repo_root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="strict",
        )
        return GitResult(result.returncode, result.stdout, result.stderr)

    return run


def _normalize(path: str) -> str:
    return path.replace("\\", "/").removeprefix("./")


def _show(git: GitRunner, ref: str, path: str, code: str):
    result = git(["show", f"{ref}:{path}"])
    if result.returncode != 0:
        return None, (
            MutationFinding(code, path, f"cannot read governed document from {ref}"),
        )
    return result.stdout, ()


def _parse_entry(raw: str):
    parts = tuple(part.strip() for part in raw.split("\t"))
    if len(parts) < 2:
        return None, (
            MutationFinding(
                "invalid-committed-diff-entry",
                ".",
                f"cannot interpret git diff entry: {parts!r}",
            ),
        )
    status = parts[0]
    if status.startswith("R"):
        if len(parts) != 3:
            return None, (
                MutationFinding(
                    "invalid-committed-rename-entry",
                    ".",
                    f"cannot interpret git rename entry: {parts!r}",
                ),
            )
        return (status, _normalize(parts[1]), _normalize(parts[2])), ()
    if len(parts) != 2:
        return None, (
            MutationFinding(
                "invalid-committed-diff-entry",
                ".",
                f"cannot interpret git diff entry: {parts!r}",
            ),
        )
    path = _normalize(parts[1])
    return (status, path, path), ()


def _semantic_definitions(text: str) -> str | None:
    lines = text.splitlines()
    for index, line in enumerate(lines):
        heading = _SEMANTIC_HEADING_RE.match(line.strip())
        if heading is None:
            continue
        level = len(heading.group(1))
        body: list[str] = []
        for following in lines[index + 1 :]:
            boundary = _HEADING_RE.match(following)
            if boundary is not None and len(boundary.group(1)) <= level:
                break
            body.append(following.rstrip())
        return "\n".join(body).strip()
    return None


def _rule_guideline(git: GitRunner, refs: Sequence[str], artifact: str) -> str | None:
    for ref in refs:
        shown = git(["show", f"{ref}:schemas/{artifact}.schema.json"])
        if shown.returncode != 0:
            continue
        try:
            config = json.loads(shown.stdout).get("config")
        except (ValueError, AttributeError):
            continue
        target = config.get("target_doc") if isinstance(config, dict) else None
        if isinstance(target, str) and target.endswith("-guideline.md"):
            return f"governance/{target}"
    return None


def _rule_flow_findings(
    git: GitRunner, merge_base: str, head_ref: str, changed: set[str]
) -> list[MutationFinding]:
    """GDC-005 section 3: a rule change carries its semantic and qualitative reconciliation."""
    rules: dict[str, str] = {}
    for path in sorted(changed):
        match = _RULE_SCHEMA_RE.match(path) or _RULE_VALIDATOR_RE.match(path)
        if match is not None:
            rules.setdefault(match.group(1), path)

    findings: list[MutationFinding] = []
    reconciled = False
    log = git(["log", "--format=%B", f"{merge_base}..{head_ref}"])
    declared_unchanged = log.returncode == 0 and any(
        line.strip() == RULE_SEMANTICS_UNCHANGED for line in log.stdout.splitlines()
    )
    for artifact, rule_path in sorted(rules.items()):
        guideline = _rule_guideline(git, (head_ref, merge_base), artifact)
        if guideline is None:
            continue
        reconciled = True
        before = _semantic_definitions(
            git(["show", f"{merge_base}:{guideline}"]).stdout
        )
        after = _semantic_definitions(git(["show", f"{head_ref}:{guideline}"]).stdout)
        if after is None:
            findings.append(
                MutationFinding(
                    "rule-semantic-definitions-missing",
                    guideline,
                    f"{rule_path} changes a rule but the guideline has no Semantic Definitions section",
                )
            )
        elif before == after and not declared_unchanged:
            findings.append(
                MutationFinding(
                    "rule-semantic-definitions-not-reconciled",
                    rule_path,
                    f"update the Semantic Definitions of {guideline} (GDC-005 section 3 step 3), "
                    f"or declare '{RULE_SEMANTICS_UNCHANGED}' in a commit message",
                )
            )

    touched = [path for path in QUALITATIVE_GOVERNANCE if path in changed]
    if reconciled and touched and len(touched) != len(QUALITATIVE_GOVERNANCE):
        for path in QUALITATIVE_GOVERNANCE:
            if path not in touched:
                findings.append(
                    MutationFinding(
                        "qualitative-governance-not-synchronized",
                        path,
                        "a rule change that updates qualitative governance must update "
                        "the quality rubric and the review score sheet together "
                        "(GDC-005 section 3 step 4)",
                    )
                )
    return findings


def audit_committed_mutation_integrity(
    repo_root: str | Path,
    *,
    base_ref: str,
    head_ref: str = "HEAD",
    git_runner: GitRunner | None = None,
) -> CommittedMutationReport:
    root = Path(repo_root).resolve()
    git = git_runner or _default_git_runner(root)

    if not isinstance(base_ref, str) or not base_ref.strip():
        return CommittedMutationReport(
            str(base_ref),
            None,
            head_ref,
            0,
            (
                MutationFinding(
                    "mutation-base-ref-invalid",
                    ".",
                    "base_ref must be a non-empty Git ref",
                ),
            ),
        )
    if not isinstance(head_ref, str) or not head_ref.strip():
        return CommittedMutationReport(
            base_ref,
            None,
            str(head_ref),
            0,
            (
                MutationFinding(
                    "mutation-head-ref-invalid",
                    ".",
                    "head_ref must be a non-empty Git ref",
                ),
            ),
        )

    merge = git(["merge-base", base_ref, head_ref])
    if merge.returncode != 0 or not merge.stdout.strip():
        return CommittedMutationReport(
            base_ref,
            None,
            head_ref,
            0,
            (
                MutationFinding(
                    "mutation-merge-base-failed",
                    ".",
                    f"cannot resolve merge-base between {base_ref} and {head_ref}",
                ),
            ),
        )

    merge_base = merge.stdout.strip().splitlines()[0].strip()
    diff = git(["diff", "--name-status", "-M", merge_base, head_ref, "--"])
    if diff.returncode != 0:
        return CommittedMutationReport(
            base_ref,
            merge_base,
            head_ref,
            0,
            (
                MutationFinding(
                    "committed-git-diff-failed",
                    ".",
                    "cannot resolve committed mutation delta",
                ),
            ),
        )

    findings: list[MutationFinding] = []
    checked = 0
    changed: set[str] = set()
    log = git(["log", "--format=%B", f"{merge_base}..{head_ref}"])
    editorial = adr_editorial_ids(log.stdout) if log.returncode == 0 else frozenset()

    for raw in diff.stdout.splitlines():
        if not raw.strip():
            continue
        entry, entry_findings = _parse_entry(raw)
        findings.extend(entry_findings)
        if entry is None:
            continue

        status, old_path, new_path = entry
        changed.update((old_path, new_path))
        governed_before = is_governed_document_path(old_path)
        governed_after = is_governed_document_path(new_path)
        if not governed_before and not governed_after:
            continue

        checked += 1

        if status.startswith("A"):
            text, read_findings = _show(
                git, head_ref, new_path, "committed-head-read-failed"
            )
            findings.extend(read_findings)
            if text is not None:
                _, parse_findings = parse_versioned_document(new_path, text)
                findings.extend(parse_findings)
            continue

        if status.startswith("D"):
            text, read_findings = _show(
                git, merge_base, old_path, "committed-baseline-read-failed"
            )
            findings.extend(read_findings)
            if text is not None:
                before, parse_findings = parse_versioned_document(old_path, text)
                findings.extend(parse_findings)
                if before is not None:
                    findings.append(
                        MutationFinding(
                            "governed-document-deletion",
                            old_path,
                            "governed documents cannot be removed as a raw deletion; use an explicit lifecycle mutation",
                        )
                    )
            continue

        old_text, old_read = _show(
            git, merge_base, old_path, "committed-baseline-read-failed"
        )
        new_text, new_read = _show(
            git, head_ref, new_path, "committed-head-read-failed"
        )
        findings.extend(old_read)
        findings.extend(new_read)
        if old_text is None or new_text is None:
            continue

        before, before_findings = parse_versioned_document(old_path, old_text)
        after, after_findings = parse_versioned_document(new_path, new_text)
        findings.extend(before_findings)
        findings.extend(after_findings)

        if before is None and after is None:
            continue
        if before is not None and after is None:
            findings.append(
                MutationFinding(
                    "governed-metadata-removal",
                    new_path,
                    "mutation removed governed document metadata",
                )
            )
            continue
        if before is None:
            continue

        assert after is not None
        findings.extend(
            validate_document_mutation(before, after, editorial_ids=editorial)
        )

    findings.extend(_rule_flow_findings(git, merge_base, head_ref, changed))

    return CommittedMutationReport(
        base_ref, merge_base, head_ref, checked, tuple(findings)
    )


def assert_committed_mutation_integrity(
    repo_root: str | Path,
    *,
    base_ref: str,
    head_ref: str = "HEAD",
    git_runner: GitRunner | None = None,
) -> CommittedMutationReport:
    report = audit_committed_mutation_integrity(
        repo_root,
        base_ref=base_ref,
        head_ref=head_ref,
        git_runner=git_runner,
    )
    if report.findings:
        raise RuntimeError(
            "Committed mutation integrity audit failed:\n  - "
            + "\n  - ".join(
                f"[{f.code}] {f.path}: {f.message}" for f in report.findings
            )
        )
    return report
