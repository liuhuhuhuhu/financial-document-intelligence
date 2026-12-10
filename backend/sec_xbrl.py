
import json
import os
import urllib.request

from financial_metrics import VERIFIED_FACTS

APPLE_CIK = "0000320193"
TARGET_ACCESSION = "0000320193-25-000079"

PERIODS = {
    2024: ("2023-10-01", "2024-09-28"),
    2025: ("2024-09-29", "2025-09-27"),
}

METRIC_TAGS = {
    "revenue": "RevenueFromContractWithCustomerExcludingAssessedTax",
    "research_and_development": "ResearchAndDevelopmentExpense",
    "net_income": "NetIncomeLoss",
}


def fetch_company_facts():
    """Download Apple's structured financial facts from SEC."""

    user_agent = os.getenv("SEC_USER_AGENT")

    if not user_agent:
        raise RuntimeError("SEC_USER_AGENT is not configured")

    url = (
        "https://data.sec.gov/api/xbrl/companyfacts/"
        f"CIK{APPLE_CIK}.json"
    )

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": user_agent,
            "Accept": "application/json",
        },
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def extract_annual_metric(facts, metric, year):
    """Extract a matching annual value from Apple's FY2025 10-K."""

    if metric not in METRIC_TAGS:
        raise ValueError("Unsupported metric")

    if year not in PERIODS:
        raise ValueError("Unsupported fiscal year")

    tag = METRIC_TAGS[metric]
    start, end = PERIODS[year]

    records = facts["us-gaap"][tag]["units"]["USD"]

    matches = [
        r["val"] for r in records
        if r.get("accn") == TARGET_ACCESSION
        and r.get("form") == "10-K"
        and r.get("start") == start
        and r.get("end") == end
    ]

    values = set(matches)

    if len(values) != 1:
        raise ValueError(
            f"Missing or conflicting value: {metric}, FY{year}"
        )

    return values.pop() / 1_000_000


def get_sec_metrics(metric, year):
    """Return structured financial data and YoY growth."""

    data = fetch_company_facts()
    facts = data["facts"]

    current = extract_annual_metric(facts, metric, year)

    previous = None
    growth = None

    if year - 1 in PERIODS:
        previous = extract_annual_metric(
            facts, metric, year - 1
        )

        if previous != 0:
            growth = round(
                (current / previous - 1) * 100, 2
            )

    return {
        "company": "Apple",
        "metric": metric,
        "fiscal_year": year,
        "value": current,
        "previous_value": previous,
        "unit": "USD millions",
        "yoy_growth_pct": growth,
        "source": "SEC XBRL",
        "accession": TARGET_ACCESSION,
    }


def validate_metrics():
    """Compare extracted facts with the reference baseline."""

    data = fetch_company_facts()
    facts = data["facts"]

    for metric in METRIC_TAGS:
        for year in PERIODS:
            actual = extract_annual_metric(
                facts, metric, year
            )

            expected = VERIFIED_FACTS["Apple"][metric][year]

            assert abs(actual - expected) < 0.01, (
                f"Validation failed: {metric} FY{year}"
            )

            print(f"{metric} FY{year}: PASS")


if __name__ == "__main__":
    validate_metrics()

    result = get_sec_metrics(
        "research_and_development", 2025
    )

    print("\nExample API result:")
    print(json.dumps(result, indent=2))
