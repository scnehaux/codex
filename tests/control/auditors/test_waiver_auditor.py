from datetime import date, datetime, timedelta

import pytest

from engine.control.auditors.waiver_auditor import audit_waiver_expirations
from engine.control.config.severity import SeverityRule
from engine.control.governance.temporal import EVALUATION_DATE_ENV


def test_audit_waiver_expirations():
    today = date.today()
    expired = (today - timedelta(days=1)).isoformat()
    expiring_soon = (today + timedelta(days=15)).isoformat()
    valid = (today + timedelta(days=60)).isoformat()

    all_doc_metadata = {
        "ADR-001": {
            "_filepath": "docs/ADR-001.md",
            "adr_type": "exception",
            "status": "accepted",
            "exception_info": {"expiry_date": expired},
        },
        "ADR-002": {
            "_filepath": "docs/ADR-002.md",
            "adr_type": "exception",
            "status": "accepted",
            "exception_info": {"expiry_date": expiring_soon},
        },
        "ADR-003": {
            "_filepath": "docs/ADR-003.md",
            "adr_type": "exception",
            "status": "accepted",
            "exception_info": {"expiry_date": valid},
        },
        "ADR-004": {
            "_filepath": "docs/ADR-004.md",
            "adr_type": "exception",
            "status": "accepted",
            # Missing expiry_date entirely
            "exception_info": {},
        },
        "ADR-005": {
            "_filepath": "docs/ADR-005.md",
            "adr_type": "exception",
            "status": "accepted",
            # Invalid date format
            "exception_info": {"expiry_date": "15-05-2023"},
        },
        "ADR-006": {
            # Not an exception, should be ignored
            "_filepath": "docs/ADR-006.md",
            "adr_type": "standard",
            "status": "accepted",
        },
        "ADR-007": None,  # Should skip None metadata
    }

    severity_levels = {r.value: "ERROR" for r in SeverityRule}
    errors = audit_waiver_expirations(all_doc_metadata, severity_levels)

    # We expect 4 errors
    assert len(errors) == 4

    # Extract messages for assertion
    messages = {err[0]: (err[1], err[2]) for err in errors}

    assert "docs/ADR-001.md" in messages
    assert messages["docs/ADR-001.md"][0] == "ERROR"
    assert "[exception_expired]" in messages["docs/ADR-001.md"][1]

    assert "docs/ADR-002.md" in messages
    assert messages["docs/ADR-002.md"][0] == "WARNING"
    assert "[exception_expiring_soon]" in messages["docs/ADR-002.md"][1]

    assert "docs/ADR-004.md" in messages
    assert messages["docs/ADR-004.md"][0] == "ERROR"
    assert "missing 'expiry_date'" in messages["docs/ADR-004.md"][1]

    assert "docs/ADR-005.md" in messages
    assert messages["docs/ADR-005.md"][0] == "ERROR"
    assert "Invalid expiry_date format" in messages["docs/ADR-005.md"][1]


def _accepted_waiver(expiry):
    return {
        "_filepath": "docs/ADR-100.md",
        "adr_type": "exception",
        "status": "accepted",
        "exception_info": {"expiry_date": expiry},
    }


@pytest.mark.parametrize(
    ("expiry", "level", "marker"),
    [
        ("2026-12-31", "ERROR", "[exception_expired] Waiver expired on 2026-12-31."),
        (
            date(2026, 12, 31),
            "ERROR",
            "[exception_expired] Waiver expired on 2026-12-31.",
        ),
        ("2027-01-16", "WARNING", "expire in 15 days on 2027-01-16."),
        (date(2027, 1, 16), "WARNING", "expire in 15 days on 2027-01-16."),
        (datetime(2027, 1, 16, 9, 30), "WARNING", "expire in 15 days on 2027-01-16."),
    ],
)
def test_quoted_and_unquoted_expiry_dates_are_the_same_value(
    monkeypatch, expiry, level, marker
):
    # An unquoted YAML date is a datetime.date; it once crashed this audit.
    monkeypatch.setenv(EVALUATION_DATE_ENV, "2027-01-01")
    severity_levels = {r.value: "ERROR" for r in SeverityRule}
    [(path, actual, message)] = audit_waiver_expirations(
        {"ADR-100": _accepted_waiver(expiry)}, severity_levels
    )
    assert (path, actual) == ("docs/ADR-100.md", level)
    assert marker in message


@pytest.mark.parametrize(
    "expiry", ["2027-02-01", date(2027, 2, 1), datetime(2027, 2, 1, 0, 0)]
)
def test_valid_expiry_in_either_form_has_no_finding(monkeypatch, expiry):
    monkeypatch.setenv(EVALUATION_DATE_ENV, "2027-01-01")
    assert audit_waiver_expirations({"ADR-100": _accepted_waiver(expiry)}, {}) == []


@pytest.mark.parametrize(
    ("exception_info", "message"),
    [
        ({"expiry_date": "2027-6-30"}, "Invalid expiry_date format '2027-6-30'"),
        ({"expiry_date": 20270630}, "Invalid expiry_date format '20270630'"),
        ({"expiry_date": "2027-02-30"}, "Invalid expiry_date format '2027-02-30'"),
        ({"expiry_date": ""}, "missing 'expiry_date'"),
        (None, "missing 'expiry_date'"),
        (["2027-06-30"], "missing 'expiry_date'"),
    ],
)
def test_malformed_or_missing_expiry_is_an_error_not_a_crash(
    monkeypatch, exception_info, message
):
    monkeypatch.setenv(EVALUATION_DATE_ENV, "2027-01-01")
    meta = _accepted_waiver(None)
    meta["exception_info"] = exception_info
    [(_, level, actual)] = audit_waiver_expirations({"ADR-100": meta}, {})
    assert level == "ERROR"
    assert message in actual
