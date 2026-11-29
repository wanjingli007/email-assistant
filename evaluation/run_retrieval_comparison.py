import json

from pathlib import Path

from evaluation.run_semantic import (
    TEST_CASES,
    run_agent
)


REPEATS = 3


def evaluate():

    results = {
        "autonomous": [],
        "guided": []
    }

    for repeat in range(REPEATS):

        print(f"\n--- Round {repeat + 1} ---")

        for subject, content, expected in TEST_CASES:

            for mode in ["autonomous", "guided"]:

                result = run_agent(
                    subject=subject,
                    content=content,
                    expected=expected,
                    use_memory=True,
                    guided_retrieval=(mode == "guided")
                )

                result["round"] = repeat + 1

                results[mode].append(result)

                print(
                    f"{mode} | "
                    f"{subject} | "
                    f"correct={result['correct']} | "
                    f"retrieved={result['retrieval_hit']}"
                )

    metrics = {}

    for mode, records in results.items():

        total = len(records)

        metrics[mode] = {
            "fact_recall_rate": sum(
                r["correct"] for r in records
            ) / total,

            "search_tool_call_rate": sum(
                r["searched_memory"] for r in records
            ) / total,

            "retrieval_hit_rate": sum(
                r["retrieval_hit"] for r in records
            ) / total,

            "average_latency": sum(
                r["latency"] for r in records
            ) / total
        }

    print("\n--- Retrieval Comparison ---")

    for mode, scores in metrics.items():

        print(f"\n{mode.upper()}")

        for name, value in scores.items():

            if name == "average_latency":
                print(f"{name}: {value:.2f}s")
            else:
                print(f"{name}: {value:.2%}")

    output_path = (
        Path(__file__).parent
        / "retrieval_comparison_results.json"
    )

    with open(output_path, "w", encoding="utf-8") as f:

        json.dump(
            {
                "metrics": metrics,
                "results": results
            },
            f,
            indent=4
        )


if __name__ == "__main__":
    evaluate()