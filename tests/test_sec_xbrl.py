
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from sec_xbrl import (
    extract_annual_metric,
    TARGET_ACCESSION,
    METRIC_TAGS,
)


def make_facts(records):
    """Create a small mock SEC Company Facts dataset."""
    tag = METRIC_TAGS["research_and_development"]

    return {
        "us-gaap": {
            tag: {
                "units": {
                    "USD": records
                }
            }
        }
    }


def make_record(value, **overrides):
    record = {
        "accn": TARGET_ACCESSION,
        "form": "10-K",
        "start": "2024-09-29",
        "end": "2025-09-27",
        "val": value,
    }
    record.update(overrides)
    return record


def test_extract_correct_value():
    facts = make_facts([
        make_record(34_550_000_000)
    ])

    result = extract_annual_metric(
        facts,
        "research_and_development",
        2025,
    )

    assert result == 34550


def test_ignore_wrong_accession():
    facts = make_facts([
        make_record(
            99_000_000_000,
            accn="wrong-accession"
        ),
        make_record(34_550_000_000),
    ])

    result = extract_annual_metric(
        facts,
        "research_and_development",
        2025,
    )

    assert result == 34550


def test_ignore_quarterly_record():
    facts = make_facts([
        make_record(
            99_000_000_000,
            form="10-Q"
        ),
        make_record(34_550_000_000),
    ])

    assert extract_annual_metric(
        facts,
        "research_and_development",
        2025,
    ) == 34550


def test_ignore_wrong_period():
    facts = make_facts([
        make_record(
            99_000_000_000,
            end="2024-09-28"
        ),
        make_record(34_550_000_000),
    ])

    assert extract_annual_metric(
        facts,
        "research_and_development",
        2025,
    ) == 34550


def test_duplicate_matching_values():
    facts = make_facts([
        make_record(34_550_000_000),
        make_record(34_550_000_000),
    ])

    assert extract_annual_metric(
        facts,
        "research_and_development",
        2025,
    ) == 34550


def test_conflicting_values():
    facts = make_facts([
        make_record(34_550_000_000),
        make_record(35_000_000_000),
    ])

    with pytest.raises(ValueError):
        extract_annual_metric(
            facts,
            "research_and_development",
            2025,
        )


def test_missing_matching_record():
    facts = make_facts([
        make_record(
            34_550_000_000,
            accn="wrong-accession"
        )
    ])

    with pytest.raises(ValueError):
        extract_annual_metric(
            facts,
            "research_and_development",
            2025,
        )


def test_unsupported_year():
    facts = make_facts([])

    with pytest.raises(ValueError):
        extract_annual_metric(
            facts,
            "research_and_development",
            2030,
        )
