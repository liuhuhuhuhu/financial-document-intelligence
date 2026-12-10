
from typing import Dict

# Verified baseline from Apple FY2025 Form 10-K.
# Monetary values are in USD millions.
# These are reference values, not automatically extracted facts.


VERIFIED_FACTS = {
    "Apple": {
        "revenue": {
            2024: 391035,
            2025: 416161,
        },
        "research_and_development": {
            2024: 31370,
            2025: 34550,
        },
        "net_income": {
            2024: 93736,
            2025: 112010,
        },
    }
}


SOURCE_URL = (
    "https://s2.q4cdn.com/470004039/files/"
    "doc_financials/2025/ar/_10-K-2025-As-Filed.pdf"
)


def calculate_yoy_growth(current, previous):
    if previous == 0:
        raise ValueError("Previous value cannot be zero")

    return round((current / previous - 1) * 100, 2)


def get_financial_metrics(
    company: str,
    metric: str,
    year: int
) -> Dict:

    if company not in VERIFIED_FACTS:
        raise ValueError("Company not supported")

    facts = VERIFIED_FACTS[company]

    if metric not in facts:
        raise ValueError("Metric not supported")

    values = facts[metric]
    previous_year = year - 1

    if year not in values:
        raise ValueError("Fiscal year not available")

    current_value = values[year]
    previous_value = values.get(previous_year)

    growth = None

    if previous_value is not None:
        growth = calculate_yoy_growth(
            current_value,
            previous_value
        )

    return {
        "company": company,
        "metric": metric,
        "fiscal_year": year,
        "value": current_value,
        "previous_year": (
            previous_year if previous_value is not None else None
        ),
        "previous_value": previous_value,
        "unit": "USD millions",
        "yoy_growth_pct": growth,
        "source": "Apple FY2025 Form 10-K",
        "source_url": SOURCE_URL,
        "verification": "manual_baseline"
    }


if __name__ == "__main__":
    result = get_financial_metrics(
        company="Apple",
        metric="research_and_development",
        year=2025
    )

    print(result)
