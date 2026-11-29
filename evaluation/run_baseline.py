import json
import time

from pathlib import Path

from email_assistant.memory import create_store
from email_assistant.triage import triage_router


def evaluate():

    # 1. Load evaluation dataset
    dataset_path = Path(__file__).parent / "dataset.json"

    with open(dataset_path, "r", encoding="utf-8") as f:
        dataset = json.load(f)

    # 2. Create a fresh memory store
    store = create_store()

    config = {
        "configurable": {
            "langgraph_user_id": "benchmark_user"
        }
    }

    results = []
    correct = 0

    # 3. Evaluate each email
    for sample in dataset:

        email = {
            "author": sample["author"],
            "to": "Jasmine Li",
            "subject": sample["subject"],
            "email_thread": sample["email_thread"]
        }

        state = {
            "email_input": email,
            "messages": []
        }

        expected = sample["expected"]

        # Measure execution time
        start = time.perf_counter()

        response = triage_router(
            state,
            config,
            store
        )

        latency = time.perf_counter() - start

        # 4. Compare prediction with ground truth
        predicted = response.update["classification"]

        is_correct = predicted == expected

        if is_correct:
            correct += 1

        # 5. Record evaluation results
        results.append(
            {
                "id": sample["id"],
                "expected": expected,
                "predicted": predicted,
                "correct": is_correct,
                "latency": latency
            }
        )

        print(
            f"Sample {sample['id']}: "
            f"expected={expected}, "
            f"predicted={predicted}, "
            f"correct={is_correct}, "
            f"latency={latency:.2f}s"
        )

    # 6. Calculate metrics
    accuracy = correct / len(dataset)

    avg_latency = (
        sum(r["latency"] for r in results)
        / len(results)
    )

    print("\n--- Evaluation Results ---")
    print(f"Total samples: {len(dataset)}")
    print(f"Correct predictions: {correct}")
    print(f"Accuracy: {accuracy:.2%}")
    print(f"Average latency: {avg_latency:.2f}s")

    # 7. Save results
    output_path = Path(__file__).parent / "baseline_results.json"

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "accuracy": accuracy,
                "average_latency": avg_latency,
                "results": results
            },
            f,
            indent=4
        )


if __name__ == "__main__":
    evaluate()