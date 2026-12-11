
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend"))

from evaluation.metrics import score_numerical_accuracy_multi


BENCHMARK_PATH = ROOT / "evaluation" / "financial_qa_benchmark.json"


def load_benchmark():
    with open(BENCHMARK_PATH, encoding="utf-8") as f:
        return json.load(f)


def main():
    from rag import rag_answer
    from financial_analyst import generate_financial_analysis

    benchmark = load_benchmark()
    print(f"Loaded {len(benchmark)} evaluation questions")

    for item in benchmark:
        if item["question_id"] != "Q08":
            continue

        question_id = item["question_id"]
        question = item["question"]


        print(f"\nEvaluating {question_id}: {question}")

     
        try:
            result = generate_financial_analysis(
                metric=item["metric"],
                year=item["fiscal_year"],
                top_k=5,
            )

            if isinstance(result, dict):
                answer = result.get("answer", "")
            else:
                answer = str(result)

            print(f"Gemini answer: {answer[:500]}")

            if item.get("expected_value") is not None:
                score = score_numerical_accuracy_multi(
                    answer,
                    item["expected_value"],
                )
                print(f"Numerical accuracy: {score}")

            elif not item["answerable"]:
                print(
                    "Abstention review required: "
                    "Check whether the model refused "
                    "to invent an unsupported answer."
                )

        except Exception as exc:
            print(f"Evaluation error: {type(exc).__name__}: {exc}")


if __name__ == "__main__":
    main()
