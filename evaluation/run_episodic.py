import json

from pathlib import Path

from email_assistant.memory import (
    create_store,
    save_example
)

from evaluation.run_procedural import classify_email


# Historical examples
TRAIN_EXAMPLES = [
    {
        "author": "Course Coordinator",
        "to": "Jasmine Li",
        "subject": "Lecture slides uploaded",
        "email_thread": "This week's lecture slides are now available."
    },
    {
        "author": "Teaching Assistant",
        "to": "Jasmine Li",
        "subject": "Lecture recording",
        "email_thread": "The latest lecture recording has been uploaded."
    }
]


# Held-out evaluation dataset
TEST_CASES = [
    (
        "Course Coordinator",
        "Tutorial materials",
        "The tutorial notes are now available on the course website.",
        "ignore",
        True
    ),
    (
        "Professor Zhao",
        "Updated lecture notes",
        "An updated version of the lecture notes has been uploaded.",
        "ignore",
        True
    ),
    (
        "Teaching Assistant",
        "Class video",
        "You can now access the video from yesterday's class.",
        "ignore",
        True
    ),
    (
        "Course Coordinator",
        "Additional reading",
        "Optional reading materials have been uploaded.",
        "ignore",
        True
    ),
    (
        "University Office",
        "Exam timetable",
        "The final examination timetable has been released.",
        "notify",
        False
    ),
    (
        "Course Coordinator",
        "Assignment deadline",
        "The assignment deadline has been changed to tomorrow.",
        "notify",
        False
    ),
    (
        "Professor Zhao",
        "Research meeting",
        "Are you available for a meeting on Friday?",
        "respond",
        False
    ),
    (
        "Marketing Team",
        "Special discount",
        "Buy our products today.",
        "ignore",
        False
    )
]


def evaluate():

    user_id = "benchmark_user"

    config = {
        "configurable": {
            "langgraph_user_id": user_id
        }
    }

    # 1. Create two independent stores
    baseline_store = create_store()

    episodic_store = create_store()

    # 2. Save historical examples
    for email in TRAIN_EXAMPLES:

        save_example(
            episodic_store,
            user_id,
            email,
            "ignore"
        )

    results = []

    # 3. Compare two agents
    for author, subject, content, expected, target in TEST_CASES:

        print(f"\n--- {subject} ---")

        baseline_prediction = classify_email(
            baseline_store,
            config,
            author,
            subject,
            content
        )

        episodic_prediction = classify_email(
            episodic_store,
            config,
            author,
            subject,
            content
        )

        results.append({
            "subject": subject,
            "expected": expected,
            "target": target,
            "baseline": baseline_prediction,
            "episodic": episodic_prediction
        })

    # 4. Calculate metrics
    metrics = {}

    target_cases = [
        r for r in results if r["target"]
    ]

    control_cases = [
        r for r in results if not r["target"]
    ]

    for mode in ["baseline", "episodic"]:

        accuracy = sum(
            r[mode] == r["expected"]
            for r in results
        ) / len(results)

        adaptation_rate = sum(
            r[mode] == r["expected"]
            for r in target_cases
        ) / len(target_cases)

        stability_rate = sum(
            r[mode] == r["expected"]
            for r in control_cases
        ) / len(control_cases)

        metrics[mode] = {
            "accuracy": accuracy,
            "adaptation_rate": adaptation_rate,
            "stability_rate": stability_rate
        }

    # 5. Print metrics
    print("\n--- Evaluation Results ---")

    for mode, scores in metrics.items():

        print(f"\n{mode.upper()}")

        for name, value in scores.items():
            print(f"{name}: {value:.2%}")

    # 6. Save results
    output_path = (
        Path(__file__).parent / "episodic_results.json"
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