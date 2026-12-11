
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
