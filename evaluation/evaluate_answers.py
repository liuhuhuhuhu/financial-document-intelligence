
import json
from pathlib import Path


BENCHMARK_PATH = (
    Path(__file__).resolve().parent
    / "financial_qa_benchmark.json"
)


def load_benchmark():
    with open(BENCHMARK_PATH, encoding="utf-8") as f:
        return json.load(f)


def main():
    benchmark = load_benchmark()

    print(f"Loaded {len(benchmark)} evaluation questions")

    for item in benchmark:
        question_id = item["question_id"]
        question = item["question"]

        if not item["answerable"]:
            print(f"{question_id}: UNANSWERABLE - {question}")
            continue

        expected_value = item.get("expected_value")

        if expected_value is not None:
            print(
                f"{question_id}: Expected = "
                f"{expected_value} {item['unit']}"
            )
        else:
            print(f"{question_id}: QUALITATIVE - {question}")


if __name__ == "__main__":
    main()
