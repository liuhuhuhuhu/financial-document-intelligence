
import sys
from pathlib import Path

import pytest

# Allow tests to import modules from backend/
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from financial_metrics import (
    calculate_yoy_growth,
    get_financial_metrics,
)


def test_rd_growth():
    """Check Apple's FY2025 R&D growth."""
    result = calculate_yoy_growth(34550, 31370)
    assert result == 10.14


def test_revenue_growth():
    """Check Apple's FY2025 revenue growth."""
    result = calculate_yoy_growth(416161, 391035)
    assert result == 6.43


def test_negative_growth():
    """Check declining financial metrics."""
    result = calculate_yoy_growth(90, 100)
    assert result == -10.0


def test_zero_previous_value():
    """Growth should reject a zero denominator."""
    with pytest.raises(ValueError):
        calculate_yoy_growth(100, 0)


def test_financial_metric_output():
    """Check the normalized financial metric structure."""
    result = get_financial_metrics(
        company="Apple",
        metric="research_and_development",
        year=2025,
    )

    assert result["value"] == 34550
    assert result["previous_value"] == 31370
    assert result["yoy_growth_pct"] == 10.14
    assert result["unit"] == "USD millions"


def test_invalid_company():
    """Unsupported companies should raise an error."""
    with pytest.raises(ValueError):
        get_financial_metrics(
            company="UnknownCompany",
            metric="revenue",
            year=2025,
        )


def test_invalid_metric():
    """Unsupported metrics should raise an error."""
    with pytest.raises(ValueError):
        get_financial_metrics(
            company="Apple",
            metric="unknown_metric",
            year=2025,
        )


def test_invalid_year():
    """Unsupported fiscal years should raise an error."""
    with pytest.raises(ValueError):
        get_financial_metrics(
            company="Apple",
            metric="revenue",
            year=2030,
        )
