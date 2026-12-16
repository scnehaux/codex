from __future__ import annotations

from hashlib import sha1, sha256
import json
from pathlib import Path
import re
import subprocess

import pytest
import yaml

from engine.control.governance.controls import load_control_registry
from engine.control.governance.scm_policy import load_scm_enforcement_policy
from engine.core.governance.versioning import SemanticVersion
from engine.control.governance.genesis import (
    _manifest_findings,
    assert_genesis_integrity,
)
from tests.support.repository import REPOSITORY_ROOT


ROOT = REPOSITORY_ROOT
EVIDENCE = "governance/github/evidence/registry-reconciliation-001.json"
AUTHORITY_REVISION = "1f0b98f60bcb321fde762f13b8f2c558c7d0015e"
SOURCE_PINS = {
    "acceptance": (
        "governance/evidence/phase10-acceptance-001.json",
        "1c9c00cdd2c411fa3ce677c06de722cc2eb1c169",
        "72b8c715b25e2c6e020f00a69e7a5706b76ac487396005e5d6d408e433030397",
    ),
    "completion": (
        "governance/evidence/phase10-completion-001.json",
        "316b41ffde1f3437afd5e82ac2be2d3dfeb191c0",
        "b1075e02801ba56dd7d0562d9ebc65877d83f2a22d55ad6ae74a50e7b5c9f585",
    ),
    "handover": (
        "governance/attested-handover.json",
        "63a62dfa78b32643415cb9618f527e535aa6a4b4",
        "b20a662fd47758ee6e1bc9fbc8d4b5f1332eafb441373a58f87138eea24dd900",
    ),
    "maintenance": (
        "governance/privileged-maintenance.json",
        "b4757230d6f0487f515d2a44ae67cf148c63c872",
        "8b957c2c4a0a5b1273ef867b3955948cecb7c95481f02924d02e1f2c3b2135bf",
    ),
}


def _evidence():
    return json.loads((ROOT / EVIDENCE).read_text(encoding="utf-8"))


def _git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])


def _canonical_digest(record):
    raw = json.dumps(
        record, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode("ascii")
    return sha256(raw).hexdigest()


@pytest.mark.parametrize("name", SOURCE_PINS)
def test_imported_authority_records_retain_reviewed_content_and_identity(name):
    source = _evidence()["sources"][name]
    path, blob, digest = SOURCE_PINS[name]
    assert source["repository"] == "scnehaux/codex-authority"
    assert source["revision"] == AUTHORITY_REVISION
    assert source["path"] == path
    assert source["git_blob"] == blob
    assert source["canonical_sha256"] == digest
    assert _canonical_digest(source["record"]) == digest


def test_bootstrap_provenance_matches_the_immutable_genesis_source():
    current = yaml.safe_load((ROOT / "governance/bootstrap-manifest.yaml").read_bytes())
    assert _manifest_findings(current) == ()
    report = assert_genesis_integrity(ROOT)
    assert report.mode == "post-genesis"
    assert report.root_commit == "35ba5f427b8fcda41e8bb3a989cdf21cdf8e31cc"
    paths = (
        _git("ls-tree", "-r", "--name-only", report.root_commit).decode().splitlines()
    )
    manifest_paths = [p for p in paths if Path(p).name == "bootstrap-manifest.yaml"]
    assert len(manifest_paths) == 1
    historical = yaml.safe_load(
        _git("cat-file", "blob", f"{report.root_commit}:{manifest_paths[0]}")
    )
    assert current["target_repository"] == historical["target_repository"]
    assert current["source"] == historical["source"]


def test_accepted_provider_rows_do_not_exceed_the_owner_approved_scope():
    evidence = _evidence()
    acceptance = evidence["sources"]["acceptance"]["record"]
    completion = evidence["sources"]["completion"]["record"]
    assert acceptance["decision"]["recommendation"] == "REC-D-018"
    assert acceptance["decision"]["method_status"] == "Accepted"
    assert completion["acceptance"]["git_blob"] == SOURCE_PINS["acceptance"][1]
    assert completion["claims"]["phase10_status_finalized"] is True
    assert completion["claims"]["effective_enforcement_proven"] is True
    for record in (acceptance, completion):
        assert record["claims"]["full_mirror_equivalence_proven"] is False
        assert record["claims"]["independent_human_review_proven"] is False
        assert record["claims"]["native_git_default_deletion_observed"] is False
    rows = {row["id"]: row for row in acceptance["rows"]}
    for control_id, expected in (
        ("CTRL-GDC-000-028", {2: "force-push", 3: "default-deletion"}),
        ("CTRL-GDC-003-003", {1: "direct-push"}),
    ):
        assert evidence["controls"][control_id]["accepted_rows"] == list(expected)
        for row_id, obligation in expected.items():
            assert rows[row_id]["obligation"] == obligation
            assert rows[row_id]["assessment"] == "accepted-under-rec-d-018"
            assert rows[row_id]["limit"]


def test_provider_assessment_remains_bound_to_unchanged_semantic_policy():
    completion = _evidence()["sources"]["completion"]["record"]
    reassessed = _evidence_003()["policy_reassessment"]
    for path, expected in completion["source"][
        "semantic_policy_blobs_unchanged"
    ].items():
        raw = _policy_before_005(path)
        current = sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if path == reassessed["path"]:
            assert reassessed["accepted_blob"] == expected
            assert current == reassessed["current_blob"]
        else:
            assert current == expected
    postmerge = completion["postmerge"]
    assert postmerge["tested_rules_unchanged"] is True
    policy = postmerge["observer"]["evidence"]["effective_policy"]
    assert policy["bypass_allowed"] is False
    assert policy["force_push_allowed"] is False
    assert policy["deletion_allowed"] is False
    assert policy["changes_require_review"] is True
    assert postmerge["observer"]["evidence"]["drift"] == []


def test_incomplete_obligations_remain_pending():
    records = {
        item.control_id: item
        for item in load_control_registry(
            ROOT / "governance/normative-control-registry.yaml"
        )
    }
    evidence = _evidence()
    for control_id in (
        "CTRL-GDC-000-026",
        "CTRL-GDC-003-004",
        "CTRL-GDC-003-010",
        "CTRL-GDC-003-011",
    ):
        assert evidence["controls"][control_id]["assessment"] == "pending"
        assert evidence["controls"][control_id]["basis"]
        assert records[control_id].evidence_status == "verified"
        assert (
            f"{EVIDENCE_003}#controls/{control_id}" in records[control_id].test_evidence
        )
        assert not any(
            ref.startswith(
                "governance/github/evidence/registry-reconciliation-001.json"
            )
            for ref in records[control_id].test_evidence
        )


def test_promotion_evidence_does_not_grant_publication_or_change_component_claims():
    sources = _evidence()["sources"]
    handover = sources["handover"]["record"]
    maintenance = sources["maintenance"]["record"]
    assert handover["state"] == "runtime-promoted"
    assert handover["runtime_package"]["source_revision"] == (
        "d835991afe6ada47a66d012a3ddc2c4350cd9ff8"
    )
    assert handover["execution"]["candidate_code_execution"] is False
    assert handover["execution"]["credentials_allowed"] is False
    assert handover["publication"]["write_enabled"] is False
    assert maintenance["bootstrap"]["enabled"] is False
    assert maintenance["permanent_runtime"]["state"] == "promoted"
    for record in (handover, maintenance):
        assert record["claims"]["effective_enforcement_proven"] is False


# Slice 13.2 evidence reconciliation 002: owner ARB records examined as review evidence.
EVIDENCE_002 = "governance/github/evidence/registry-reconciliation-002.json"
REGISTRY = ROOT / "governance/normative-control-registry.yaml"
PROFILE = ROOT / "governance/framework/profiles/scnehaux-codex-default.yaml"
ARB_AUTHORITY_REVISION = "42c3ed6eaf5d32be941e6157a7630bab0774da9c"
RECORD_PATH = re.compile(
    r"governance/arb-approvals/(GDC-\d{3})-1\.0\.0-([0-9a-f]{40})\.json"
)
SCORE = re.compile(r"(9|10)/10")
CLOSED_SLICES = {
    "Slice 13.1 Root-of-Trust Release Classification",
    "Slice 13.3 Runtime Authority Closure",
    "Slice 13.4 Release Metadata Binding",
    "Slice 13.5 Stable GDC Baseline",
    "Slice 13.2 Registry Evidence Reconciliation",
}


def _evidence_002():
    return json.loads((ROOT / EVIDENCE_002).read_text(encoding="utf-8"))


def _registry():
    return {item.control_id: item for item in load_control_registry(REGISTRY)}


def _doc_meta(path):
    text = path.read_text(encoding="utf-8")
    return yaml.safe_load(text.split("---", 2)[1])["doc_meta"]


def test_owner_records_retain_reviewed_content_and_identity():
    sources = _evidence_002()["sources"]
    assert sources["repository"] == "scnehaux/codex-authority"
    assert sources["revision"] == ARB_AUTHORITY_REVISION
    assert sources["arb_gate"]["path"] == "src/codex_authority/arb_gate.py"
    assert sources["arb_gate"]["minimum_score_pattern"] == SCORE.pattern
    for document, source in sources["arb_approvals"].items():
        record = source["record"]
        match = RECORD_PATH.fullmatch(source["path"])
        assert match is not None, document
        assert match.group(1) == document
        assert re.fullmatch(r"[0-9a-f]{40}", source["git_blob"])
        assert _canonical_digest(record) == source["canonical_sha256"]
        assert record["kind"] == "codex-arb-approval-record"
        assert record["schema_version"] == 1
        assert record["decision"] == "approve"
        subject = record["subject"]
        assert subject["repository"] == "scnehaux/codex"
        assert subject["document"] == document
        assert subject["head_sha"] == match.group(2)
        assert (subject["status"], subject["version"]) == ("approved", "1.0.0")
        assert record["review"]["rubric"] == "GDC-002"
        assert SCORE.fullmatch(record["review"]["score"])


def test_every_required_gdc_has_an_owner_record_for_its_approved_head():
    required = yaml.safe_load(PROFILE.read_text(encoding="utf-8"))["governance"][
        "required_baseline_ids"
    ]
    records = _evidence_002()["sources"]["arb_approvals"]
    assert sorted(records) == sorted(required)
    pull_requests = [
        records[doc]["record"]["subject"]["pull_request"] for doc in required
    ]
    assert len(set(pull_requests)) == len(required)
    for document in required:
        (path,) = (ROOT / "governance").glob(f"{document}-*.md")
        meta = _doc_meta(path)
        # The 002 records approved 1.0.0; a later patch carries its own exact-head record.
        assert meta["status"] == "approved", document
        assert SemanticVersion.parse(meta["version"]) >= SemanticVersion(1, 0, 0), (
            document
        )


def test_single_person_review_is_disclosed_not_claimed_as_two_party():
    evidence = _evidence_002()
    claims = evidence["claims"]
    assert claims["owner_review_recorded_for_every_required_gdc"] is True
    for claim in (
        "two_party_review_proven",
        "independent_human_review_proven",
        "provider_observation_performed",
        "consumer_architecture_conformance_proven",
    ):
        assert claims[claim] is False, claim
    for source in evidence["sources"]["arb_approvals"].values():
        assert source["record"]["review_exception"]["author_is_approver"] is True
    limits = " ".join(evidence["claim_limits"])
    assert "Level 4" in limits and "release notes" in limits
    assert "GDC-000 record was created after its merge" in limits


def test_examined_controls_are_bound_to_this_assessment():
    registry = _registry()
    controls = _evidence_002()["controls"]
    assert controls
    for control_id, entry in controls.items():
        record = registry[control_id]
        assert entry["assessment"] == "verified"
        assert entry["method"] == "examine"
        assert entry["basis"]
        assert record.evidence_status == "verified"
        assert record.enforcement_mode != "automated"
        assert f"{EVIDENCE_002}#controls/{control_id}" in record.test_evidence


def test_reclassifications_match_the_registry():
    registry = _registry()
    reclassified = _evidence_002()["reclassifications"]
    assert set(reclassified) == {
        "CTRL-GDC-000-006",
        "CTRL-GDC-000-009",
        "CTRL-GDC-000-017",
        "CTRL-GDC-000-022",
        "CTRL-GDC-003-002",
    }
    for control_id, change in reclassified.items():
        assert change["from"] == "root-of-trust"
        assert change["reason"]
        assert registry[control_id].release_class == change["to"]


def test_no_pending_control_targets_a_closed_slice():
    for record in _registry().values():
        if record.evidence_status != "verified":
            assert record.target_phase not in CLOSED_SLICES, record.control_id


def test_no_root_of_trust_control_remains_pending():
    pending_roots = {
        record.control_id
        for record in _registry().values()
        if record.release_class == "root-of-trust"
        and record.evidence_status != "verified"
    }
    assert pending_roots == set()


# Slice 13.2 evidence reconciliation 003: provider negatives, check-source binding and pre-root continuity.
EVIDENCE_003 = "governance/github/evidence/registry-reconciliation-003.json"
PROVIDER_AUTHORITY_REVISION = "6c73661681d21d8e2715af16f10f776e563de507"
ACTIONS_APP_ID = 15368
AUTHORITY_APP_ID = 4864946
RECONCILED_003 = {
    "CTRL-GDC-000-026",
    "CTRL-GDC-002-003",
    "CTRL-GDC-003-004",
    "CTRL-GDC-003-005",
    "CTRL-GDC-003-006",
    "CTRL-GDC-003-010",
    "CTRL-GDC-003-011",
}


def _evidence_003():
    return json.loads((ROOT / EVIDENCE_003).read_text(encoding="utf-8"))


def _status_checks(ruleset):
    (rule,) = [r for r in ruleset["rules"] if r["type"] == "required_status_checks"]
    return rule["parameters"]


def test_reconciliation_003_sources_are_pinned_to_authority():
    sources = _evidence_003()["sources"]
    assert sources["repository"] == "scnehaux/codex-authority"
    assert sources["revision"] == PROVIDER_AUTHORITY_REVISION
    for key in (
        "provider_negative_001",
        "provider_negative_001_responses",
        "provider_negative_002",
        "provider_negative_002_responses",
        "provider_negative_002_programs",
    ):
        assert sources[key]["path"].startswith(
            "governance/evidence/provider-negative-00"
        )
        assert re.fullmatch(r"[0-9a-f]{40}", sources[key]["git_blob"]), key
    for key in ("provider_negative_001_responses", "provider_negative_002_responses"):
        assert re.fullmatch(r"[0-9a-f]{64}", sources[key]["sha256"]), key
    fixtures = [run["fixture"] for run in sources["runs"].values() if "fixture" in run]
    assert len(fixtures) == 3
    assert all(f.startswith("scnehaux/codex-provider-proof-") for f in fixtures)
    for row in _evidence_003()["rows"].values():
        assert row["request_id"]
        if row["method"] != "GET" and "run" in row:
            fixture = sources["runs"][row["run"]]["fixture"]
            assert row["endpoint"].startswith("repos/" + fixture + "/")


def test_provider_rows_show_negative_and_control_pairs():
    rows = _evidence_003()["rows"]
    assert rows["direct_update_control"]["http_status"] == 200
    assert rows["direct_update_rejected"]["http_status"] == 422
    assert "pull request" in rows["direct_update_rejected"]["message"]
    for name in ("merge_commit_rejected", "rebase_rejected"):
        assert rows[name]["http_status"] == 405
    assert rows["squash_accepted"]["merged"] is True
    assert rows["failing_check_rejected"]["http_status"] == 405
    assert "is failing" in rows["failing_check_rejected"]["message"]
    assert rows["passing_check_accepted"]["merged"] is True
    pairs = (
        ("behind_main_rejected", "behind_main_accepted_without_strict"),
        ("user_status_rejected_by_bound_check", "user_status_accepted_without_binding"),
    )
    for negative, positive in pairs:
        assert rows[negative]["http_status"] == 405
        assert rows[positive]["http_status"] == 200
        assert rows[negative]["request_body"] == rows[positive]["request_body"]
        assert rows[negative]["endpoint"] == rows[positive]["endpoint"]
    relaxed = rows["strict_relaxed"]["request_body"]["required_status_checks"]
    assert relaxed["parameters"]["strict_required_status_checks_policy"] is False
    unbound = rows["binding_removed"]["request_body"]["required_status_checks"]
    assert all(
        "integration_id" not in c
        for c in unbound["parameters"]["required_status_checks"]
    )
    assert (
        "expected GitHub app" in rows["user_status_rejected_by_bound_check"]["message"]
    )
    assert rows["new_head_without_check_rejected"]["http_status"] == 405
    assert rows["head_branch_deleted_after_merge"]["http_status"] == 404


def test_production_rules_after_binding_match_the_projection():
    evidence = _evidence_003()
    after = evidence["production_after_binding"]["ruleset"]
    before = evidence["production_before_binding"]["ruleset"]
    assert after["bypass_actors"] == [] and after["enforcement"] == "active"
    assert _status_checks(after)["required_status_checks"] == [
        {"context": "Governance Qualification", "integration_id": ACTIONS_APP_ID},
        {"context": "Codex Governance Authority", "integration_id": AUTHORITY_APP_ID},
    ]
    assert _status_checks(before)["required_status_checks"][0] == {
        "context": "Governance Qualification"
    }
    desired = json.loads(
        (ROOT / "governance/github/main-ruleset.json").read_text(encoding="utf-8")
    )
    assert (
        _status_checks(desired)["required_status_checks"][0]
        == _status_checks(after)["required_status_checks"][0]
    )
    assert _status_checks(after)["strict_required_status_checks_policy"] is True
    (pull,) = [r for r in after["rules"] if r["type"] == "pull_request"]
    assert pull["parameters"]["allowed_merge_methods"] == ["squash"]
    assert {"deletion", "non_fast_forward", "required_linear_history"} <= {
        r["type"] for r in after["rules"]
    }
    settings = evidence["production_after_binding"]["repository_settings"]
    assert settings["delete_branch_on_merge"] is True
    policy = load_scm_enforcement_policy(ROOT)
    assert policy.qualification.candidate.source_bound is True


def test_policy_reassessment_adds_only_the_candidate_source_binding():
    reassessed = _evidence_003()["policy_reassessment"]
    raw = _policy_before_005(reassessed["path"])
    line = reassessed["added_line"].encode() + b"\n"
    assert raw.count(line) == 1
    original = raw.replace(line, b"", 1)
    blob = sha1(b"blob " + str(len(original)).encode() + b"\0" + original).hexdigest()
    assert blob == reassessed["accepted_blob"]


def test_main_history_exceptions_are_disclosed_and_predate_the_ruleset():
    history = _evidence_003()["main_history"]
    exceptions = history["exceptions"]
    assert len(exceptions) == 3
    assert history["without_merged_pull_request"] == list(exceptions)
    assert history["without_qualification"] == list(exceptions)[:2]
    assert (
        history["first_parent_commits"]
        - history["governance_qualification_success_by_actions"]
        == 2
    )
    assert "Genesis root" in exceptions[history["without_qualification"][0]]
    assert history["ruleset_created_at"].startswith("2026-09-14")
    claims = _evidence_003()["claims"]
    assert claims["pre_root_qualification_proven"] is False
    limits = " ".join(_evidence_003()["claim_limits"])
    assert "release notes" in limits and "accepted by the owner" in limits


def test_reconciliation_003_controls_are_bound_to_the_registry():
    evidence = _evidence_003()
    registry = _registry()
    assert set(evidence["controls"]) == RECONCILED_003
    for control_id, entry in evidence["controls"].items():
        record = registry[control_id]
        assert entry["assessment"] == "verified"
        assert entry["method"] in evidence["methods"]
        assert entry["basis"]
        assert all(name in evidence["rows"] for name in entry["rows"])
        assert record.evidence_status == "verified"
        assert record.release_class == "root-of-trust"
        assert f"{EVIDENCE_003}#controls/{control_id}" in record.test_evidence
    for claim in (
        "full_mirror_equivalence_proven",
        "effective_enforcement_proven",
        "two_party_review_proven",
    ):
        assert evidence["claims"][claim] is False, claim


# Slice 13.2 evidence reconciliation 004: dead code, coverage integrity and the rule reconciliation flow.
EVIDENCE_004 = "governance/github/evidence/registry-reconciliation-004.json"
RECONCILED_004 = {
    "CTRL-GDC-001-013",
    "CTRL-GDC-001-014",
    "CTRL-GDC-001-015",
    "CTRL-GDC-005-010",
    "CTRL-GDC-005-012",
    "CTRL-GDC-005-013",
}


def _evidence_004():
    return json.loads((ROOT / EVIDENCE_004).read_text(encoding="utf-8"))


def _names(paths):
    import ast

    defined, used = set(), set()
    for path in paths:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                defined.add(node.name)
            elif isinstance(node, ast.Name):
                used.add(node.id)
            elif isinstance(node, ast.Attribute):
                used.add(node.attr)
    return defined, used


def test_reconciliation_004_dispositions_hold_in_the_source():
    audit = _evidence_004()["dead_code_audit"]
    defined, _ = _names(sorted((ROOT / "engine" / "control").rglob("*.py")))
    _, used = _names(sorted((ROOT / "engine").rglob("*.py")))
    assert len(audit["findings"]) == 9
    for finding in audit["findings"]:
        assert (ROOT / finding["path"]).is_file()
        assert finding["basis"]
        if finding["disposition"] == "removed":
            assert finding["name"] not in defined, finding["name"]
        else:
            assert finding["disposition"] == "wired"
            assert finding["name"] in defined and finding["name"] in used
    assert audit["unreferenced_after"] == 0
    assert _evidence_004()["commented_out_code"]["findings_after"] == 0


def test_reconciliation_004_coverage_record_matches_the_gate():
    import tomllib

    record = _evidence_004()["coverage_integrity"]
    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    floor = pyproject["tool"]["scnehaux"]["coverage"]["per_file_min"]
    assert record["per_file_floor"] == floor
    assert record["lowest_engine_control_file"]["percent"] >= floor
    assert record["total_percent"] >= floor
    assert record["exclusions"] == [] and record["pragmas"] == 0


def test_reconciliation_004_uncovered_failure_paths_are_disclosed():
    paths = _evidence_004()["failure_paths"]
    missed = paths["not_executed"]
    assert paths["executed"] + len(missed) == paths["raise_statements"]
    assert paths["executed"] / paths["raise_statements"] >= 0.9
    for item in missed:
        assert item["path"].startswith("engine/control/")
        assert (ROOT / item["path"]).is_file()
        assert item["line"] > 0 and item["function"]


def test_reconciliation_004_rule_flow_rows_name_existing_tests():
    flow = _evidence_004()["rule_reconciliation_flow"]
    tests = (ROOT / flow["test_module"]).read_text(encoding="utf-8")
    gate = (ROOT / flow["gate"]).read_text(encoding="utf-8")
    assert flow["declaration"] in gate
    outcomes = {row["expected"] for row in flow["rows"].values()}
    assert outcomes == {"accepted", "refused"}
    for name, row in flow["rows"].items():
        assert f"def {row['test']}(" in tests, name
        if row["expected"] == "refused":
            assert f'"{row["finding"]}"' in gate, name
        else:
            assert row["finding"] is None, name


def test_reconciliation_004_controls_are_bound_to_the_registry():
    evidence = _evidence_004()
    registry = _registry()
    assert set(evidence["controls"]) == RECONCILED_004
    for control_id, entry in evidence["controls"].items():
        record = registry[control_id]
        assert entry["assessment"] == "verified"
        assert entry["method"] in evidence["methods"]
        assert entry["basis"]
        assert all(name in evidence for name in entry["rows"])
        assert record.evidence_status == "verified"
        assert record.release_class == "root-of-trust"
        assert f"{EVIDENCE_004}#controls/{control_id}" in record.test_evidence
    for claim in (
        "branch_reachability_proven",
        "mutation_testing_performed",
        "production_rule_change_observed",
        "two_party_review_proven",
    ):
        assert evidence["claims"][claim] is False, claim


EVIDENCE_005 = "governance/github/evidence/registry-reconciliation-005.json"
RELEASE_TAG_OBJECT = "7ec7b6ee101d466427a95efa74b77e1b84e83177"
# Slice 14.4 narrowed the STD status enum to the four GDC-004 phases, which is the
# gap Reconciliation 005 recorded for CTRL-GDC-007-008.
RESOLVED_AFTER_005 = {"CTRL-GDC-007-008"}
CORRECTED_005 = {
    "CTRL-GDC-007-008",
    "CTRL-GDC-008-002",
    "CTRL-GDC-009-001",
    "CTRL-GDC-009-006",
    "CTRL-GDC-010-012",
    "CTRL-GDC-011-001",
    "CTRL-GDC-011-002",
    "CTRL-GDC-011-004",
}


def _evidence_005():
    return json.loads((ROOT / EVIDENCE_005).read_text(encoding="utf-8"))


def _policy_before_005(path):
    """Policy bytes as reconciliation 003 left them: reconciliation 005 reverted."""
    raw = (ROOT / path).read_bytes().replace(b"\r\n", b"\n")
    change = _evidence_005()["policy_reassessment"]
    if path != change["path"]:
        return raw
    appended = change["appended"].encode()
    assert raw.endswith(appended)
    raw = raw[: -len(appended)]
    before, after = (change["replaced"][k].encode() + b"\n" for k in ("from", "to"))
    assert raw.count(after) == 1
    return raw.replace(after, before)


def test_reconciliation_005_release_tag_refusals_have_controls():
    release_tag = _evidence_005()["release_tag"]
    test = release_tag["negative_test"]
    assert test["result"] == "passed" and test["actor_bypass"] == "never"
    assert test["release_tag"]["remote_before"] == RELEASE_TAG_OBJECT
    assert test["release_tag"]["remote_after"] == RELEASE_TAG_OBJECT
    assert test["release_tag"]["restored"] is False
    assert test["control_tag"]["remaining_after"] is False
    assert test["ruleset_before"] == test["ruleset_after"]
    pairs = {}
    for step in test["steps"]:
        protected = step["ref"] == "refs/tags/governance-v1.0.0"
        assert step["passed"] and step["outcome"] == step["expected"]
        assert step["outcome"] == ("refused" if protected else "accepted")
        # Outcomes come from the remote ref state, and refusals from a rule.
        final = step["attempts"][-1]
        assert step["rule_violation"] is protected is final["rule_violation"]
        if protected:
            assert len(step["attempts"]) == 1
            assert final["ref_after"] == step["ref_before"]
        else:
            moved = test["control_tag"]["move_target"]
            assert final["ref_after"] == (
                moved if step["operation"] == "move" else None
            )
        pairs.setdefault((step["channel"], step["operation"]), set()).add(protected)
    assert pairs == {
        (channel, operation): {False, True}
        for channel in ("git-push", "rest-api")
        for operation in ("move", "delete")
    }
    # The discarded first run is disclosed: its protected refusals held too.
    (earlier,) = release_tag["earlier_attempts"]
    assert earlier["record"]["result"] == "failed" and earlier["disposition"]
    assert earlier["record"]["release_tag"]["remote_after"] == RELEASE_TAG_OBJECT
    for step in earlier["record"]["steps"]:
        if step["ref"] == "refs/tags/governance-v1.0.0":
            assert step["outcome"] == "refused"
            assert any("Repository rule violations" in line for line in step["output"])


def test_reconciliation_005_production_tag_ruleset_matches_the_projection():
    from engine.adapters.scm.github_live import normalize_release_tag_ruleset
    from engine.control.governance.scm_observer import desired_effective_policy

    observed = _evidence_005()["release_tag"]["production_observation"]
    ruleset = observed["ruleset"]
    desired = json.loads(
        (ROOT / "governance/github/release-tags-ruleset.json").read_text(
            encoding="utf-8"
        )
    )
    for key in (
        "name",
        "target",
        "enforcement",
        "conditions",
        "rules",
        "bypass_actors",
    ):
        assert ruleset[key] == desired[key]
    assert ruleset["current_user_can_bypass"] == "never"
    assert observed["tag_ref"]["object"] == RELEASE_TAG_OBJECT
    effective = normalize_release_tag_ruleset(ruleset)
    wanted = desired_effective_policy(load_scm_enforcement_policy(ROOT))
    assert all(getattr(wanted, key) == value for key, value in effective.items())
    tested = _evidence_005()["release_tag"]["negative_test"]["ruleset_before"]
    assert {k: tested[k] for k in ("id", "rules", "conditions", "updated_at")} == {
        k: ruleset[k] for k in ("id", "rules", "conditions", "updated_at")
    }


def test_reconciliation_005_policy_reassessment_only_adds_release_tags():
    change = _evidence_005()["policy_reassessment"]
    raw = (ROOT / change["path"]).read_bytes().replace(b"\r\n", b"\n")
    assert (
        sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        == (change["current_blob"])
    )
    before = _policy_before_005(change["path"])
    base = sha1(b"blob " + str(len(before)).encode() + b"\0" + before).hexdigest()
    assert base == change["base_blob"]
    assert base == _evidence_003()["policy_reassessment"]["current_blob"]


def test_reconciliation_005_controls_are_bound_to_the_registry():
    evidence = _evidence_005()
    registry = _registry()
    assert set(evidence["controls"]) == {"CTRL-GDC-003-020"}
    for control_id, entry in evidence["controls"].items():
        record = registry[control_id]
        assert entry["assessment"] == "verified"
        assert entry["method"] in evidence["methods"]
        assert record.evidence_status == "verified"
        assert record.release_class == "root-of-trust"
        assert f"{EVIDENCE_005}#controls/{control_id}" in record.test_evidence
    assert set(evidence["registry_corrections"]) == CORRECTED_005
    for control_id, entry in evidence["registry_corrections"].items():
        record = registry[control_id]
        assert record.release_class == "consumer-artifact"
        assert entry["before"]["evidence_status"] == "verified"
        assert entry["after"]["evidence_status"] == "pending"
        if control_id in RESOLVED_AFTER_005:
            # A later slice removed the gap named in the basis; the record is
            # verified again against new evidence, not the evidence 005 refused.
            assert record.evidence_status == "verified"
            assert record.test_evidence
            continue
        assert record.evidence_status == "pending"
        assert record.enforcement_mode == entry["after"]["enforcement_mode"]
        assert record.test_evidence == ()
        assert entry["basis"]
