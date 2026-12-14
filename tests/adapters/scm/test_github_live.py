from __future__ import annotations

import pytest

from engine.adapters.scm.github_live import (
    find_ruleset_summary,
    normalize_github_ruleset,
    normalize_release_tag_ruleset,
    observe_github_state,
)
from engine.control.governance.scm_policy import assert_scm_enforcement_policy
from tests.support.repository import REPOSITORY_ROOT


POLICY = assert_scm_enforcement_policy(REPOSITORY_ROOT)
RULESETS = [
    {"id": 7, "name": "main-governance"},
    {"id": 8, "name": "governance-release-tags"},
]
RELEASE_TAG_FIELDS = (
    "release_tag_pattern",
    "release_tag_deletion_allowed",
    "release_tag_update_allowed",
    "release_tag_bypass_allowed",
)


def _tag_detail():
    return {
        "name": "governance-release-tags",
        "target": "tag",
        "enforcement": "active",
        "bypass_actors": [],
        "conditions": {
            "ref_name": {"include": ["refs/tags/governance-v*"], "exclude": []}
        },
        "rules": [
            {"type": "deletion"},
            {"type": "update"},
            {"type": "non_fast_forward"},
        ],
    }


def _observe(tag_detail, rulesets=RULESETS):
    return observe_github_state(
        repository="scnehaux/codex",
        observed_revision="abc",
        policy=POLICY,
        rulesets_payload=rulesets,
        ruleset_detail=_detail(),
        release_tag_detail=tag_detail,
        observation_time="2026-12-15T00:00:00+00:00",
    )


def _detail():
    return {
        "name": "main-governance",
        "enforcement": "active",
        "bypass_actors": [],
        "rules": [
            {"type": "deletion"},
            {"type": "non_fast_forward"},
            {"type": "required_linear_history"},
            {
                "type": "pull_request",
                "parameters": {
                    "allowed_merge_methods": ["squash"],
                    "dismiss_stale_reviews_on_push": True,
                    "require_code_owner_review": False,
                    "require_last_push_approval": False,
                    "required_approving_review_count": 0,
                    "required_review_thread_resolution": True,
                },
            },
            {
                "type": "required_status_checks",
                "parameters": {
                    "strict_required_status_checks_policy": True,
                    "required_status_checks": [
                        {
                            "context": "Governance Qualification",
                            "integration_id": 15368,
                        },
                        {
                            "context": "Codex Governance Authority",
                            "integration_id": 4242,
                        },
                    ],
                },
            },
        ],
    }


def test_find_ruleset_summary_is_strict():
    assert find_ruleset_summary([]) is None
    assert find_ruleset_summary([{"id": 1, "name": "main-governance"}])["id"] == 1
    with pytest.raises(ValueError, match="multiple"):
        find_ruleset_summary(
            [
                {"id": 1, "name": "main-governance"},
                {"id": 2, "name": "main-governance"},
            ]
        )


def test_normalized_ruleset_matches_current_effective_policy():
    effective = normalize_github_ruleset(_detail(), POLICY)
    assert effective.force_push_allowed is False
    assert effective.required_approvals == 0
    assert effective.candidate_check_context == "Governance Qualification"
    assert effective.candidate_check_source_bound is True
    assert effective.external_authority_check_required is True
    assert effective.external_authority_check_context == "Codex Governance Authority"
    assert effective.external_authority_source_bound is True


def test_absent_ruleset_is_observed_not_installed_and_drifted():
    evidence = observe_github_state(
        repository="scnehaux/codex",
        observed_revision="abc",
        policy=POLICY,
        rulesets_payload=[],
        ruleset_detail=None,
        branch_protection_error="HTTP 403",
        observation_time="2026-09-05T00:00:00+00:00",
    )
    assert evidence.observation_state == "observed"
    assert evidence.installed_state == "not-installed"
    assert evidence.enforcement_state == "unknown"
    assert evidence.drift_state == "drifted"


def test_inaccessible_rulesets_are_unknown_not_absent():
    evidence = observe_github_state(
        repository="scnehaux/codex",
        observed_revision="unknown",
        policy=POLICY,
        rulesets_payload=None,
        ruleset_detail=None,
        rulesets_error="HTTP 403",
        observation_time="2026-09-05T00:00:00+00:00",
    )
    assert evidence.observation_state == "unknown"
    assert evidence.installed_state == "unknown"
    assert evidence.drift_state == "unknown"


def test_aligned_live_ruleset_has_zero_semantic_drift():
    evidence = observe_github_state(
        repository="scnehaux/codex",
        observed_revision="abc",
        policy=POLICY,
        rulesets_payload=RULESETS,
        ruleset_detail=_detail(),
        release_tag_detail=_tag_detail(),
        observation_time="2026-09-05T00:00:00+00:00",
    )
    assert evidence.installed_state == "installed"
    assert evidence.enforcement_state == "active"
    assert evidence.drift_state == "aligned"


def test_github_live_fail_closed_and_partial_observation_paths():
    with pytest.raises(ValueError, match="response must be a list"):
        find_ruleset_summary({})

    with pytest.raises(ValueError, match="detail must be a mapping"):
        normalize_github_ruleset({}, POLICY)

    empty_rules = normalize_github_ruleset({"rules": None}, POLICY)
    assert empty_rules.changes_require_review is False
    assert empty_rules.force_push_allowed is True
    assert empty_rules.external_authority_check_required is False
    assert empty_rules.external_authority_source_bound is False
    assert empty_rules.candidate_check_source_bound is False

    missing_external = _detail()
    status = next(
        rule
        for rule in missing_external["rules"]
        if rule["type"] == "required_status_checks"
    )
    status["parameters"]["required_status_checks"] = [
        {"context": "Governance Qualification", "integration_id": 15368}
    ]
    evidence = observe_github_state(
        repository="scnehaux/codex",
        observed_revision="abc",
        policy=POLICY,
        rulesets_payload=RULESETS,
        ruleset_detail=missing_external,
        release_tag_detail=_tag_detail(),
        observation_time="2026-09-05T00:00:00+00:00",
    )
    assert "external_authority_check_required" in evidence.drift
    assert "external_authority_check_context" in evidence.drift
    assert "external_authority_source_bound" in evidence.drift

    unbound_external = _detail()
    status = next(
        rule
        for rule in unbound_external["rules"]
        if rule["type"] == "required_status_checks"
    )
    status["parameters"]["required_status_checks"][1].pop("integration_id")
    evidence = observe_github_state(
        repository="scnehaux/codex",
        observed_revision="abc",
        policy=POLICY,
        rulesets_payload=RULESETS,
        ruleset_detail=unbound_external,
        release_tag_detail=_tag_detail(),
        observation_time="2026-09-05T00:00:00+00:00",
    )
    assert evidence.drift == ("external_authority_source_bound",)

    for candidate in (
        {"context": "Governance Qualification"},
        {"context": "Governance Qualification", "integration_id": 4242},
    ):
        unbound_candidate = _detail()
        status = next(
            rule
            for rule in unbound_candidate["rules"]
            if rule["type"] == "required_status_checks"
        )
        status["parameters"]["required_status_checks"][0] = candidate
        evidence = observe_github_state(
            repository="scnehaux/codex",
            observed_revision="abc",
            policy=POLICY,
            rulesets_payload=RULESETS,
            ruleset_detail=unbound_candidate,
            release_tag_detail=_tag_detail(),
            observation_time="2026-09-05T00:00:00+00:00",
        )
        assert evidence.drift == ("candidate_check_source_bound",)

    evidence = observe_github_state(
        repository="scnehaux/codex",
        observed_revision="abc",
        policy=POLICY,
        rulesets_payload=RULESETS,
        ruleset_detail=None,
        observation_time="2026-09-05T00:00:00+00:00",
    )
    assert evidence.observation_state == "unknown"
    assert evidence.installed_state == "installed"
    assert evidence.enforcement_state == "unknown"


def test_release_tag_ruleset_is_normalized_from_the_live_tag_ruleset():
    effective = normalize_release_tag_ruleset(_tag_detail())
    assert effective == {
        "release_tag_pattern": "governance-v*",
        "release_tag_deletion_allowed": False,
        "release_tag_update_allowed": False,
        "release_tag_bypass_allowed": False,
    }
    assert _observe(_tag_detail()).drift == ()


def test_absent_or_inactive_release_tag_ruleset_protects_nothing():
    absent = _observe(None, rulesets=RULESETS[:1])
    assert absent.drift == RELEASE_TAG_FIELDS[:3]
    assert "governance-release-tags is not installed" in absent.notes[-1]
    for key, value in (("enforcement", "evaluate"), ("target", "branch")):
        detail = _tag_detail()
        detail[key] = value
        assert _observe(detail).drift == RELEASE_TAG_FIELDS[:3]


def test_weakened_release_tag_ruleset_is_drift():
    for rule in ("update", "non_fast_forward"):
        detail = _tag_detail()
        detail["rules"] = [r for r in detail["rules"] if r["type"] != rule]
        assert _observe(detail).drift == ("release_tag_update_allowed",)
    detail = _tag_detail()
    detail["rules"] = detail["rules"][1:]
    assert _observe(detail).drift == ("release_tag_deletion_allowed",)
    detail = _tag_detail()
    detail["bypass_actors"] = [{"actor_type": "RepositoryRole", "actor_id": 5}]
    assert _observe(detail).drift == ("release_tag_bypass_allowed",)
    for ref_name in (
        {"include": ["refs/tags/v*"], "exclude": []},
        {"include": ["refs/tags/governance-v*", "refs/tags/x"], "exclude": []},
        {
            "include": ["refs/tags/governance-v*"],
            "exclude": ["refs/tags/governance-v0*"],
        },
        {"include": ["governance-v*"], "exclude": []},
    ):
        detail = _tag_detail()
        detail["conditions"] = {"ref_name": ref_name}
        assert _observe(detail).drift == ("release_tag_pattern",)


def test_unreadable_release_tag_ruleset_detail_is_unknown():
    evidence = _observe(None)
    assert evidence.observation_state == "unknown"
    assert evidence.installed_state == "installed"
    assert evidence.drift_state == "unknown"
    assert "release tag ruleset" in evidence.notes[-1]
