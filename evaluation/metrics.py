
import re


def extract_usd_millions(answer: str):
    """
    Extract a financial amount from an answer
    and normalize it to USD millions.

    Supports examples:
    - $34.55 billion
    - $34,550 million
    - USD 34550 million

    Returns None when no supported amount is found.
    """
    pattern = (
        r"(?:\$|USD\s*)"
        r"([\d,]+(?:\.\d+)?)"
        r"\s*(billion|million)\b"
    )

    match = re.search(pattern, answer, re.IGNORECASE)

    if not match:
        return None

    value = float(match.group(1).replace(",", ""))
    unit = match.group(2).lower()

    if unit == "billion":
        return value * 1000

    return value


def score_numerical_accuracy(
    answer: str,
    expected_value: float,
    tolerance: float = 0.01,
):
    """
    Compare an extracted amount with the expected
    USD millions value.
    """
    extracted = extract_usd_millions(answer)

    if extracted is None:
        return {
            "passed": False,
            "extracted_value": None,
            "expected_value": expected_value,
            "reason": "No supported monetary amount found",
        }

    error = abs(extracted - expected_value)

    return {
        "passed": error <= tolerance,
        "extracted_value": extracted,
        "expected_value": expected_value,
        "reason": "OK" if error <= tolerance else "Value mismatch",
    }


def extract_all_usd_millions(answer: str):
    """
    Extract all USD monetary amounts, normalized to millions.
    """
    pattern = (
        r"(?:\$|USD\s*)"
        r"([\d,]+(?:\.\d+)?)"
        r"\s*(billion|million)\b"
    )

    matches = re.findall(pattern, answer, re.IGNORECASE)

    values = []
    for raw_value, unit in matches:
        value = float(raw_value.replace(",", ""))
        if unit.lower() == "billion":
            value *= 1000
        values.append(value)

    return values


def score_numerical_accuracy_multi(
    answer: str,
    expected_value: float,
    tolerance: float = 0.01,
):
    """
    Check whether the expected amount appears among
    all extracted monetary values.
    """
    extracted_values = extract_all_usd_millions(answer)

    if not extracted_values:
        return {
            "passed": False,
            "extracted_values": [],
            "expected_value": expected_value,
            "reason": "No supported monetary amounts found",
        }

    passed = any(
        abs(value - expected_value) <= tolerance
        for value in extracted_values
    )

    return {
        "passed": passed,
        "extracted_values": extracted_values,
        "expected_value": expected_value,
        "reason": "OK" if passed else "Value mismatch",
    }
