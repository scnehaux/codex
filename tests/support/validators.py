from __future__ import annotations

from functools import lru_cache

from engine.control.config.severity import BlockingSeverity, SeverityRule
from engine.control.validators.base import BaseValidator
from tests.support.repository import REPOSITORY_ROOT


def _assert_complete_severities(levels: dict, blocking) -> None:
    """Reject test overrides that drift from the declared severity rules and blocking levels."""
    rules = {rule.value for rule in SeverityRule}
    if set(levels) != rules:
        raise RuntimeError(f"severity override drift: {sorted(set(levels) ^ rules)}")
    declared = {severity.value for severity in BlockingSeverity}
    if set(blocking) != declared:
        raise RuntimeError(
            f"blocking override drift: {sorted(set(blocking) ^ declared)}"
        )


def _thaw(value):
    if hasattr(value, "items"):
        return {key: _thaw(item) for key, item in value.items()}
    if isinstance(value, tuple):
        return [_thaw(item) for item in value]
    return value


@lru_cache(maxsize=1)
def _get_real_config() -> tuple[dict, dict, tuple]:
    from engine.control.framework.executable import compile_framework

    framework = compile_framework(REPOSITORY_ROOT)
    return (
        _thaw(framework.validation_rules),
        dict(framework.governance.severity_levels),
        framework.blocking_severities,
    )


def runtime_rules() -> dict:
    """Return a mutable test projection of the compiled runtime policy."""
    rules, _, _ = _get_real_config()
    return _thaw(rules)


def make_validator(
    cls=BaseValidator,
    file_path: str = "/fake/test.md",
    content: str = "",
    doc_meta: dict | None = None,
    rules: dict | None = None,
    domain_schema: dict | None = None,
    all_doc_ids: set | None = None,
    all_doc_metadata: dict | None = None,
    filename: str | None = None,
):
    """Construct a validator using real validated repository configuration."""
    if doc_meta is None:
        doc_meta = {}
    if rules is None:
        rules = {}
    if all_doc_ids is None:
        all_doc_ids = set()
    if all_doc_metadata is None:
        all_doc_metadata = {}

    real_global, real_severity, real_blocking = _get_real_config()

    merged_rules = dict(real_global)
    merged_rules.update(rules)

    merged_severity = dict(real_severity)
    if "severity_levels" in rules:
        merged_severity.update(rules["severity_levels"])

    merged_blocking = tuple(rules.get("blocking_severities", list(real_blocking)))

    _assert_complete_severities(merged_severity, merged_blocking)

    validator = cls(
        file_path=file_path,
        content=content,
        doc_meta=doc_meta,
        global_rules=merged_rules,
        domain_schema=domain_schema or {},
        all_doc_ids=all_doc_ids,
        all_doc_metadata=all_doc_metadata,
        severity_levels=merged_severity,
        blocking_severities=merged_blocking,
    )
    if filename is not None:
        validator.filename = filename
    return validator
