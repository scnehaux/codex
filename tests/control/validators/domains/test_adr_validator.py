from tests.support.validators import make_validator
import os

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))


def _global_rules():
    from tests.support.validators import runtime_rules

    return runtime_rules()


from datetime import date, timedelta

import pytest

from engine.control.governance.temporal import EVALUATION_DATE_ENV
from engine.control.validators.domains.adr_validator import ADRValidator


def test_adr_exception_expired():
    past = date.today() - timedelta(days=1)
    meta = {
        "adr_type": "exception",
        "status": "accepted",
        "exception_info": {"expiry_date": past},
    }
    rules = {
        "rules": {
            "metadata": {
                "exception_info_required_fields": ["expiry_date"],
                "allowed_types": ["standard", "exception"],
            }
        },
        "severity_levels": {},
    }
    v = make_validator(
        cls=ADRValidator, doc_meta=meta, rules=rules, filename="ADR-001.md"
    )
    v.validate_type_specific()
    assert any("has expired" in msg for sev, msg in v.errors)


def _exception_validator(expiry):
    meta = {
        "adr_type": "exception",
        "status": "accepted",
        "exception_info": {"expiry_date": expiry},
    }
    rules = {
        "rules": {
            "metadata": {
                "exception_info_required_fields": ["expiry_date"],
                "allowed_types": ["standard", "exception"],
            }
        },
        "severity_levels": {},
    }
    v = make_validator(
        cls=ADRValidator, doc_meta=meta, rules=rules, filename="ADR-001.md"
    )
    v.validate_type_specific()
    return v


@pytest.mark.parametrize("expiry", ["2026-12-31", date(2026, 12, 31)])
def test_adr_exception_expiry_reads_quoted_and_unquoted_dates(monkeypatch, expiry):
    # A quoted string was never checked before; both forms are one value now.
    monkeypatch.setenv(EVALUATION_DATE_ENV, "2027-01-01")
    v = _exception_validator(expiry)
    assert any("has expired on 2026-12-31" in msg for _, msg in v.errors)


@pytest.mark.parametrize(
    "expiry", ["2027-01-01", date(2027, 1, 1), "2026-6-30", 20261231, None]
)
def test_adr_exception_not_past_or_unparsable_is_left_to_other_rules(
    monkeypatch, expiry
):
    # Expiry on the evaluation date is still valid; malformed or missing dates
    # are reported by the waiver audit and the schema, not here.
    monkeypatch.setenv(EVALUATION_DATE_ENV, "2027-01-01")
    assert not any(
        "has expired" in msg for _, msg in _exception_validator(expiry).errors
    )


# ---------- SAD ----------
