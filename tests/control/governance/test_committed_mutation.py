from __future__ import annotations

import json
import subprocess

from engine.control.governance.committed_mutation import (
    audit_committed_mutation_integrity,
)
from engine.control.governance.genesis import GitResult


def run(root, *args):
    return subprocess.run(
        ["git", "-C", str(root), *args],
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def init(root):
    run(root, "init", "-b", "main")
    run(root, "config", "user.email", "test@example.com")
    run(root, "config", "user.name", "Test")
    return root


def doc(doc_id, version, body="body"):
    return (
        "---\n"
        "doc_meta:\n"
        f"  id: {doc_id}\n"
        f"  version: {version}\n"
        "  status: draft\n"
        "---\n"
        f"# Test\n\n{body}\n"
    )


def commit(root, message):
    run(root, "add", "-A")
    run(root, "commit", "-m", message)
    return run(root, "rev-parse", "HEAD").stdout.strip()


def test_valid_bump_passes(tmp_path):
    root = init(tmp_path)
    gov = root / "governance"
    gov.mkdir()
    path = gov / "GDC-900-test.md"
    path.write_text(doc("GDC-900", "0.0.1"), encoding="utf-8")
    base = commit(root, "base")
    path.write_text(doc("GDC-900", "0.0.2", "changed ŝ"), encoding="utf-8")
    commit(root, "change")
    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert report.ok and report.merge_base == base and report.checked_mutations == 1


def test_missing_bump_fails(tmp_path):
    root = init(tmp_path)
    gov = root / "governance"
    gov.mkdir()
    path = gov / "GDC-901-test.md"
    path.write_text(doc("GDC-901", "0.0.1"), encoding="utf-8")
    base = commit(root, "base")
    path.write_text(doc("GDC-901", "0.0.1", "changed"), encoding="utf-8")
    commit(root, "change")
    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert any(f.code == "version-bump-required" for f in report.findings)


def test_deletion_fails(tmp_path):
    root = init(tmp_path)
    gov = root / "governance"
    gov.mkdir()
    path = gov / "GDC-902-test.md"
    path.write_text(doc("GDC-902", "0.0.1"), encoding="utf-8")
    base = commit(root, "base")
    path.unlink()
    commit(root, "delete")
    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert any(f.code == "governed-document-deletion" for f in report.findings)


def test_rename_with_bump_passes(tmp_path):
    root = init(tmp_path)
    gov = root / "governance"
    gov.mkdir()
    old = gov / "GDC-903-old.md"
    new = gov / "GDC-903-new.md"
    old.write_text(doc("GDC-903", "0.0.1"), encoding="utf-8")
    base = commit(root, "base")
    old.rename(new)
    new.write_text(doc("GDC-903", "0.0.2", "renamed"), encoding="utf-8")
    commit(root, "rename")
    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert report.ok and report.checked_mutations == 1


def test_identity_mutation_and_metadata_removal_fail(tmp_path):
    root = init(tmp_path)
    gov = root / "governance"
    gov.mkdir()
    path = gov / "GDC-904-test.md"
    path.write_text(doc("GDC-904", "0.0.1"), encoding="utf-8")
    base = commit(root, "base")
    path.write_text(doc("GDC-X", "0.0.2"), encoding="utf-8")
    commit(root, "id")
    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert any(f.code == "document-id-mutation" for f in report.findings)

    base2 = run(root, "rev-parse", "HEAD").stdout.strip()
    path.write_text("# no metadata\n", encoding="utf-8")
    commit(root, "remove")
    report2 = audit_committed_mutation_integrity(root, base_ref=base2)
    assert any(f.code == "governed-metadata-removal" for f in report2.findings)


def test_new_governed_document_allowed(tmp_path):
    root = init(tmp_path)
    (root / "README.txt").write_text("base\n", encoding="utf-8")
    base = commit(root, "base")
    gov = root / "governance"
    gov.mkdir()
    (gov / "GDC-905-test.md").write_text(doc("GDC-905", "0.0.1"), encoding="utf-8")
    commit(root, "add")
    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert report.ok and report.checked_mutations == 1


def test_invalid_refs_and_git_failures_fail_closed(tmp_path):
    root = init(tmp_path)
    (root / "README.txt").write_text("x\n", encoding="utf-8")
    commit(root, "base")
    assert (
        audit_committed_mutation_integrity(root, base_ref="").findings[0].code
        == "mutation-base-ref-invalid"
    )
    assert (
        audit_committed_mutation_integrity(root, base_ref="HEAD", head_ref="")
        .findings[0]
        .code
        == "mutation-head-ref-invalid"
    )
    assert (
        audit_committed_mutation_integrity(root, base_ref="missing").findings[0].code
        == "mutation-merge-base-failed"
    )

    mapping = {
        ("merge-base", "base", "HEAD"): GitResult(0, "abc\n", ""),
        ("diff", "--name-status", "-M", "abc", "HEAD", "--"): GitResult(1, "", "boom"),
    }

    def runner(args):
        return mapping.get(tuple(args), GitResult(1, "", "missing"))

    report = audit_committed_mutation_integrity(
        tmp_path, base_ref="base", git_runner=runner
    )
    assert report.findings[0].code == "committed-git-diff-failed"


def test_malformed_diff_and_read_failures(tmp_path):
    diff = "bad\nR100\tone\nM\tgovernance/GDC-907-test.md\textra\nM\tgovernance/GDC-908-test.md\n"
    mapping = {
        ("merge-base", "base", "HEAD"): GitResult(0, "abc\n", ""),
        ("diff", "--name-status", "-M", "abc", "HEAD", "--"): GitResult(0, diff, ""),
    }

    def runner(args):
        return mapping.get(tuple(args), GitResult(1, "", "missing"))

    report = audit_committed_mutation_integrity(
        tmp_path, base_ref="base", git_runner=runner
    )
    codes = {f.code for f in report.findings}
    assert "invalid-committed-diff-entry" in codes
    assert "invalid-committed-rename-entry" in codes
    assert "committed-baseline-read-failed" in codes
    assert "committed-head-read-failed" in codes


def test_added_malformed_governed_document_fails_closed(tmp_path):
    root = init(tmp_path)
    (root / "README.txt").write_text("base\n", encoding="utf-8")
    base = commit(root, "base")

    gov = root / "governance"
    gov.mkdir()
    path = gov / "GDC-909-test.md"
    path.write_text(
        "---\ndoc_meta:\n  id: GDC-909\n  version: nope\n---\n# invalid\n",
        encoding="utf-8",
    )
    commit(root, "add-invalid")

    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert any(f.code == "invalid-version" for f in report.findings)


def test_non_governed_and_blank_committed_delta_is_ignored(tmp_path):
    diff = "\nM\tREADME.txt\n"
    mapping = {
        ("merge-base", "base", "HEAD"): GitResult(0, "abc\n", ""),
        ("diff", "--name-status", "-M", "abc", "HEAD", "--"): GitResult(
            0,
            diff,
            "",
        ),
    }

    def runner(args):
        return mapping.get(tuple(args), GitResult(1, "", "unexpected"))

    report = audit_committed_mutation_integrity(
        tmp_path,
        base_ref="base",
        git_runner=runner,
    )

    assert report.ok
    assert report.checked_mutations == 0


def test_plain_governed_path_to_plain_is_ignored(tmp_path):
    root = init(tmp_path)
    gov = root / "governance"
    gov.mkdir()
    path = gov / "notes.md"
    path.write_text("# plain v1\n", encoding="utf-8")
    base = commit(root, "base")

    path.write_text("# plain v2\n", encoding="utf-8")
    commit(root, "change")

    report = audit_committed_mutation_integrity(root, base_ref=base)

    assert report.ok
    assert report.checked_mutations == 1


def test_plain_governed_path_can_become_new_versioned_document(tmp_path):
    root = init(tmp_path)
    gov = root / "governance"
    gov.mkdir()
    path = gov / "notes.md"
    path.write_text("# plain\n", encoding="utf-8")
    base = commit(root, "base")

    path.write_text(
        "---\n"
        "doc_meta:\n"
        "  id: NOTE-001\n"
        "  version: 0.0.1\n"
        "  status: draft\n"
        "---\n"
        "# promoted\n",
        encoding="utf-8",
    )
    commit(root, "promote")

    report = audit_committed_mutation_integrity(root, base_ref=base)

    assert report.ok
    assert report.checked_mutations == 1


def test_assert_committed_mutation_integrity_success_and_failure(tmp_path):
    from engine.control.governance.committed_mutation import (
        assert_committed_mutation_integrity,
    )

    root = init(tmp_path)
    gov = root / "governance"
    gov.mkdir()
    path = gov / "GDC-910-test.md"
    path.write_text(doc("GDC-910", "0.0.1"), encoding="utf-8")
    base = commit(root, "base")

    path.write_text(
        doc("GDC-910", "0.0.2", "valid change"),
        encoding="utf-8",
    )
    commit(root, "valid")

    report = assert_committed_mutation_integrity(
        root,
        base_ref=base,
    )
    assert report.ok

    failing_base = run(root, "rev-parse", "HEAD").stdout.strip()
    path.write_text(
        doc("GDC-910", "0.0.2", "invalid no bump"),
        encoding="utf-8",
    )
    commit(root, "invalid")

    import pytest

    with pytest.raises(
        RuntimeError,
        match="Committed mutation integrity audit failed",
    ):
        assert_committed_mutation_integrity(
            root,
            base_ref=failing_base,
        )


def guideline(version, semantics, extra=""):
    return doc(
        "GDC-906",
        version,
        "## 2. Policy\n\n### 2.3 Semantic Definitions\n\n"
        f"{semantics}\n\n### 2.4 Next\n\nUnrelated text.{extra}",
    )


def schema(target="GDC-906-widget-guideline.md", rule="1"):
    config = {"target_doc": target} if target is not None else {}
    return json.dumps({"config": config, "properties": {"rule": {"const": rule}}})


def rule_repo(tmp_path):
    root = init(tmp_path)
    (root / "governance").mkdir()
    (root / "schemas").mkdir()
    (root / "templates").mkdir()
    validators = root / "engine" / "control" / "validators" / "domains"
    validators.mkdir(parents=True)
    (root / "governance" / "GDC-906-widget-guideline.md").write_text(
        guideline("0.0.1", "A widget has one rule."), encoding="utf-8"
    )
    (root / "governance" / "GDC-002-quality-rubric.md").write_text(
        doc("GDC-002", "0.0.1"), encoding="utf-8"
    )
    (root / "templates" / "review-score-sheet.md").write_text(
        "sheet\n", encoding="utf-8"
    )
    (root / "schemas" / "widget.schema.json").write_text(schema(), encoding="utf-8")
    (validators / "widget_validator.py").write_text("RULE = 1\n", encoding="utf-8")
    return root, commit(root, "base")


def codes(report):
    return sorted(f.code for f in report.findings)


def test_rule_change_without_semantic_definitions_is_refused(tmp_path):
    root, base = rule_repo(tmp_path)
    (root / "schemas" / "widget.schema.json").write_text(
        schema(rule="2"), encoding="utf-8"
    )
    (root / "governance" / "GDC-906-widget-guideline.md").write_text(
        guideline("0.0.2", "A widget has one rule.", extra="\nOther edit."),
        encoding="utf-8",
    )
    commit(root, "tighten the widget rule")

    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert codes(report) == ["rule-semantic-definitions-not-reconciled"]
    assert report.findings[0].path == "schemas/widget.schema.json"


def test_rule_change_with_semantic_definitions_passes(tmp_path):
    root, base = rule_repo(tmp_path)
    (root / "schemas" / "widget.schema.json").write_text(
        schema(rule="2"), encoding="utf-8"
    )
    (root / "governance" / "GDC-906-widget-guideline.md").write_text(
        guideline("0.0.2", "A widget has rule two, because rule one was ambiguous."),
        encoding="utf-8",
    )
    commit(root, "tighten the widget rule")

    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert report.ok


def test_validator_change_needs_semantics_or_an_explicit_declaration(tmp_path):
    root, base = rule_repo(tmp_path)
    path = (
        root / "engine" / "control" / "validators" / "domains" / "widget_validator.py"
    )
    path.write_text("RULE = 1  # same rule\n", encoding="utf-8")
    commit(root, "refactor the widget validator")
    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert codes(report) == ["rule-semantic-definitions-not-reconciled"]
    assert (
        report.findings[0].path
        == "engine/control/validators/domains/widget_validator.py"
    )

    path.write_text("RULE = 1  # same rule, renamed\n", encoding="utf-8")
    commit(root, "rename only\n\nRule-Semantics: unchanged")
    assert audit_committed_mutation_integrity(root, base_ref=base).ok


def test_rule_change_with_a_guideline_lacking_semantic_definitions_is_refused(tmp_path):
    root, base = rule_repo(tmp_path)
    (root / "schemas" / "widget.schema.json").write_text(
        schema(rule="2"), encoding="utf-8"
    )
    (root / "governance" / "GDC-906-widget-guideline.md").write_text(
        doc("GDC-906", "0.0.2", "## 2. Policy\n\nNo definitions."), encoding="utf-8"
    )
    commit(root, "drop the definitions")

    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert codes(report) == ["rule-semantic-definitions-missing"]
    assert report.findings[0].path == "governance/GDC-906-widget-guideline.md"


def test_rule_change_must_synchronize_both_qualitative_artifacts(tmp_path):
    root, base = rule_repo(tmp_path)
    (root / "schemas" / "widget.schema.json").write_text(
        schema(rule="2"), encoding="utf-8"
    )
    (root / "governance" / "GDC-906-widget-guideline.md").write_text(
        guideline("0.0.2", "A widget now needs a measured NFR."), encoding="utf-8"
    )
    (root / "governance" / "GDC-002-quality-rubric.md").write_text(
        doc("GDC-002", "0.0.2", "new NFR criterion"), encoding="utf-8"
    )
    commit(root, "rubric only")
    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert codes(report) == ["qualitative-governance-not-synchronized"]
    assert report.findings[0].path == "templates/review-score-sheet.md"

    (root / "templates" / "review-score-sheet.md").write_text(
        "sheet\nNFR row\n", encoding="utf-8"
    )
    commit(root, "score sheet too")
    assert audit_committed_mutation_integrity(root, base_ref=base).ok


def test_qualitative_artifacts_alone_and_unguided_schemas_are_not_rule_changes(
    tmp_path,
):
    root, base = rule_repo(tmp_path)
    (root / "governance" / "GDC-002-quality-rubric.md").write_text(
        doc("GDC-002", "0.0.2", "promotion metadata only"), encoding="utf-8"
    )
    (root / "schemas" / "radar.schema.json").write_text(
        schema(target=None), encoding="utf-8"
    )
    (root / "schemas" / "broken.schema.json").write_text("[1]", encoding="utf-8")
    commit(root, "unrelated changes")

    assert audit_committed_mutation_integrity(root, base_ref=base).ok


def adr(status, decision="Use PostgreSQL.", compliance="None."):
    return (
        "---\n"
        "doc_meta:\n"
        "  id: ADR-GLB-001\n"
        f"  status: {status}\n"
        "---\n"
        "# ADR-GLB-001 Database\n\n"
        "## Status\n\n| Date | Status |\n\n"
        "## Context\n\nWe need storage.\n\n"
        "## Decision Drivers\n\nCost.\n\n"
        f"## Decision\n\n{decision}\n\n"
        "## Consequences\n\nOne engine.\n\n"
        f"## Compliance Impact\n\n{compliance}\n"
    )


def adr_repo(tmp_path, status):
    root = init(tmp_path)
    decisions = root / "decisions" / "_global"
    decisions.mkdir(parents=True)
    path = decisions / "ADR-GLB-001-database.md"
    path.write_text(adr(status), encoding="utf-8")
    return root, path, commit(root, "base")


def test_accepted_adr_core_content_cannot_change(tmp_path):
    root, path, base = adr_repo(tmp_path, "accepted")
    path.write_text(adr("accepted", decision="Use MySQL."), encoding="utf-8")
    commit(root, "change the decision")

    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert codes(report) == ["adr-immutable-content-mutation"]
    assert report.findings[0].path == "decisions/_global/ADR-GLB-001-database.md"
    assert "Decision must not change" in report.findings[0].message


def test_rejected_adr_core_content_cannot_change_but_a_declared_typo_fix_can(
    tmp_path,
):
    root, path, base = adr_repo(tmp_path, "rejected")
    path.write_text(adr("rejected", decision="Use PostgreSQL!"), encoding="utf-8")
    commit(root, "fix a typo\n\nADR-Editorial: ADR-GLB-002")
    assert codes(audit_committed_mutation_integrity(root, base_ref=base)) == [
        "adr-immutable-content-mutation"
    ]

    run(root, "commit", "--allow-empty", "-m", "typo\n\nADR-Editorial: ADR-GLB-001")
    assert audit_committed_mutation_integrity(root, base_ref=base).ok


def test_accepted_adr_status_and_compliance_impact_stay_editable(tmp_path):
    root, path, base = adr_repo(tmp_path, "accepted")
    path.write_text(
        adr("superseded", compliance="Superseded by ADR-GLB-002."), encoding="utf-8"
    )
    commit(root, "supersede")
    report = audit_committed_mutation_integrity(root, base_ref=base)
    assert report.ok and report.checked_mutations == 1


def test_proposed_adr_may_change_and_needs_no_version(tmp_path):
    root, path, base = adr_repo(tmp_path, "proposed")
    path.write_text(adr("accepted", decision="Use MySQL."), encoding="utf-8")
    commit(root, "accept a revised decision")
    assert audit_committed_mutation_integrity(root, base_ref=base).ok


def test_adr_identity_and_deletion_stay_protected(tmp_path):
    root, path, base = adr_repo(tmp_path, "accepted")
    path.write_text(
        adr("accepted").replace("id: ADR-GLB-001", "id: ADR-GLB-009"), encoding="utf-8"
    )
    commit(root, "rename the id")
    assert codes(audit_committed_mutation_integrity(root, base_ref=base)) == [
        "document-id-mutation"
    ]

    path.unlink()
    commit(root, "delete")
    assert codes(audit_committed_mutation_integrity(root, base_ref=base)) == [
        "governed-document-deletion"
    ]
