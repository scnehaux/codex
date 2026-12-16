from tests.support.validators import make_validator
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))


def _global_rules():
    from tests.support.validators import runtime_rules

    return runtime_rules()


from engine.control.validators.domains.std_validator import STDValidator


def test_std_hold_status():
    rules = {"rules": {"metadata": {}}, "severity_levels": {}}
    v = make_validator(
        cls=STDValidator,
        doc_meta={"status": "hold"},
        rules=rules,
        filename="STD-001.md",
    )
    v.validate_type_specific()
    assert any("retirement phase" in msg for sev, msg in v.errors)


# GDC-004 section 2.1 / GDC-007 section 2.4.1: an STD declares one of four phases.
STD_PHASES = ("assessed", "trial", "adopted", "hold")


def _std_schema_validator():
    import json
    from pathlib import Path

    from jsonschema import Draft7Validator
    from referencing import Registry, Resource

    schemas = Path(ROOT) / "schemas"
    base = json.loads((schemas / "base.schema.json").read_text(encoding="utf-8"))
    std = json.loads((schemas / "std.schema.json").read_text(encoding="utf-8"))
    registry = Registry().with_resource(base["$id"], Resource.from_contents(base))
    return Draft7Validator(std, registry=registry), std


def _std(status):
    return {
        "filename": "STD-GLB-001-api-design.md",
        "doc_meta": {
            "id": "STD-GLB-001",
            "title": "API Design",
            "owner": "Platform Team",
            "version": "1.0.0",
            "status": status,
            "classification": "internal",
            "governed_by": ["GDC-007"],
            "created_date": "2026-12-01",
        },
    }


def test_std_status_enum_is_exactly_the_four_phases():
    _, std = _std_schema_validator()
    status = std["definitions"]["metadata_rules"]["properties"]["doc_meta"]["allOf"][1][
        "properties"
    ]["status"]
    assert tuple(status["enum"]) == STD_PHASES


def test_std_schema_refuses_a_status_that_is_not_a_phase():
    validator, _ = _std_schema_validator()
    for status in STD_PHASES:
        assert not [
            e for e in validator.iter_errors(_std(status)) if "status" in e.json_path
        ]
    for status in ("draft", "approved", "proposed", "deprecated"):
        errors = [
            e for e in validator.iter_errors(_std(status)) if "status" in e.json_path
        ]
        assert errors, f"STD status {status!r} was accepted"


def test_every_std_phase_has_a_lifecycle_class():
    from engine.control.governance.lifecycle import (
        semantic_lifecycle,
        validation_profile,
    )

    assert {status: semantic_lifecycle("STD", status) for status in STD_PHASES} == {
        "assessed": "pre-baseline",
        "trial": "pre-baseline",
        "adopted": "baseline-bearing",
        "hold": "retired",
    }
    assert {validation_profile("STD", status) for status in STD_PHASES} == {"full"}
    assert semantic_lifecycle("STD", "draft") is None


def test_adopted_std_needs_a_stable_version():
    from engine.control.validators.metadata_rules import (
        _validate_approved_version_stability,
    )

    rules = {"rules": {}, "severity_levels": {}}
    for status, version, refused in (
        ("adopted", "0.3.0", True),
        ("adopted", "1.0.0", False),
        ("trial", "0.3.0", False),
        ("assessed", "0.1.0", False),
    ):
        v = make_validator(doc_meta={"status": status, "version": version}, rules=rules)
        v.doc_type_name = "STD"
        _validate_approved_version_stability(v)
        assert bool(v.errors) is refused, (status, version)


def test_std_hold_is_a_warning_not_a_blocking_error():
    from engine.control.framework.executable import executable_framework

    governance = executable_framework().governance
    severity = governance.severity_levels["operational_stability_violation"]
    assert severity == "WARNING"
    assert severity not in executable_framework().blocking_severities


# ---------- GDC ----------
