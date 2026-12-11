
import json
from pathlib import Path

import pytest


BENCHMARK_PATH = (
    Path(__file__).resolve().parents[1]
    / "evaluation"
    / "financial_qa_benchmark.json"
)


@pytest.fixture(scope="module")
def benchmark():
    with open(BENCHMARK_PATH, encoding="utf-8") as f:
        return json.load(f)


def test_benchmark_is_not_empty(benchmark):
    assert isinstance(benchmark, list)
    assert len(benchmark) > 0


def test_question_ids_are_unique(benchmark):
    ids = [item["question_id"] for item in benchmark]
    assert len(ids) == len(set(ids))


def test_all_questions_have_required_fields(benchmark):
    for item in benchmark:
        assert item["question_id"]
        assert item["question"]
        assert isinstance(item["answerable"], bool)


def test_numerical_questions_have_ground_truth(benchmark):
    for item in benchmark:
        if item.get("expected_value") is not None:
            assert item["answerable"] is True
            assert item["metric"]
            assert isinstance(item["fiscal_year"], int)
            assert isinstance(item["expected_value"], (int, float))
            assert item["unit"] == "USD millions"


def test_unanswerable_questions_require_abstention(benchmark):
    for item in benchmark:
        if item["answerable"] is False:
            assert item["expected_behavior"] == "abstain"
            assert item["reason"]


def test_apple_rd_2025_ground_truth(benchmark):
    item = next(
        x for x in benchmark
        if x["question_id"] == "Q08"
    )
    assert item["metric"] == "research_and_development"
    assert item["fiscal_year"] == 2025
    assert item["expected_value"] == 34550


from evaluation.metrics import score_numerical_accuracy


def test_numerical_accuracy_correct_value():
    result = score_numerical_accuracy(
        "Apple spent $34.55 billion on R&D.",
        expected_value=34550,
    )
    assert result["passed"] is True
    assert result["extracted_value"] == 34550


def test_numerical_accuracy_incorrect_value():
    result = score_numerical_accuracy(
        "Apple spent $31.37 billion on R&D.",
        expected_value=34550,
    )
    assert result["passed"] is False
    assert result["extracted_value"] == 31370


def test_numerical_accuracy_missing_amount():
    result = score_numerical_accuracy(
        "Apple increased its research spending.",
        expected_value=34550,
    )
    assert result["passed"] is False
    assert result["extracted_value"] is None
