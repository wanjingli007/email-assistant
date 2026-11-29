import json

from pathlib import Path

from langchain_core.messages import HumanMessage, AIMessage

from email_assistant.memory import create_store, get_prompt
from email_assistant.triage import triage_router
from email_assistant.optimizer import update_from_feedback


# Held-out evaluation dataset
TEST_CASES = [
    (
        "Alice Jones",
        "Meeting request",
        "Can we meet tomorrow?",
        "respond",
        "ignore"
    ),
    (
        "Alice Jones",
        "Project update",
        "Could you send me your project progress?",
        "respond",
        "ignore"
    ),
    (
        "Alice Jones",
        "Technical support",
        "Could you help me resolve this technical issue?",
        "respond",
        "ignore"
    ),
    (
        "Alice Jones",
        "Document confirmation",
        "Please confirm that you received the document.",
        "respond",
        "ignore"
    ),
    (
        "Professor Zhao",
        "Research meeting",
        "Are you available for a meeting on Friday?",
        "respond",
        "respond"
    ),
    (
        "University Office",
        "Exam timetable",
        "The exam timetable has been released.",
        "notify",
        "notify"
    ),
    (
        "Marketing Team",
        "Special promotion",
        "Buy our products today.",
        "ignore",
        "ignore"
    ),
    (
        "Bob Smith",
        "Technical support",
        "Could you help me resolve this technical issue?",
        "respond",
        "respond"
    )
]


def classify_email(store, config, author, subject, content):

    state = {
        "email_input": {
            "author": author,
            "to": "Jasmine Li",
            "subject": subject,
            "email_thread": content
        },
        "messages": []
    }

    result = triage_router(
        state,
        config,
        store
    )

    return result.update["classification"]


def evaluate():

    store = create_store()

    user_id = "benchmark_user"

    config = {
        "configurable": {
            "langgraph_user_id": user_id
        }
    }

    results = []

    # 1. Evaluate before learning
    print("\n--- Before Learning ---")

    for author, subject, content, before, after in TEST_CASES:

        predicted = classify_email(
            store, config, author, subject, content
        )

        results.append({
            "author": author,
            "subject": subject,
            "expected_before": before,
            "expected_after": after,
            "predicted_before": predicted
        })

    # 2. Separate training example
    training_email = {
        "author": "Alice Jones",
        "subject": "Interview confirmation",
        "email_thread": "Please confirm your interview time."
    }

    training_prediction = classify_email(
        store,
        config,
        training_email["author"],
        training_email["subject"],
        training_email["email_thread"]
    )

    messages = [
        HumanMessage(content=str(training_email)),
        AIMessage(content=training_prediction)
    ]

    # 3. Learn from user feedback
    print("\n--- Learning from Feedback ---")

    changed = update_from_feedback(
        store=store,
        user_id=user_id,
        messages=messages,
        feedback=(
            "Always ignore emails from Alice Jones, "
            "even if they contain direct questions "
            "or urgent requests."
        )
    )

    print("Changed prompts:", changed)

    print(
        get_prompt(store, user_id, "triage_ignore")
    )

    # 4. Evaluate after learning
    print("\n--- After Learning ---")

    for i, case in enumerate(TEST_CASES):

        author, subject, content, before, after = case

        predicted = classify_email(
            store, config, author, subject, content
        )

        results[i]["predicted_after"] = predicted

    # 5. Calculate metrics
    before_correct = 0
    after_correct = 0

    adaptation_correct = 0
    adaptation_total = 0

    stability_correct = 0
    stability_total = 0

    for r in results:

        if r["predicted_before"] == r["expected_before"]:
            before_correct += 1

        if r["predicted_after"] == r["expected_after"]:
            after_correct += 1

        if r["expected_before"] != r["expected_after"]:

            adaptation_total += 1

            if r["predicted_after"] == r["expected_after"]:
                adaptation_correct += 1

        else:

            stability_total += 1

            if r["predicted_after"] == r["expected_after"]:
                stability_correct += 1

    metrics = {
        "accuracy_before": before_correct / len(results),
        "accuracy_after": after_correct / len(results),
        "adaptation_rate": adaptation_correct / adaptation_total,
        "stability_rate": stability_correct / stability_total
    }

    print("\n--- Evaluation Results ---")

    for name, value in metrics.items():
        print(f"{name}: {value:.2%}")

    # 6. Save results
    output_path = (
        Path(__file__).parent / "procedural_results.json"
    )

    with open(output_path, "w", encoding="utf-8") as f:

        json.dump(
            {
                "metrics": metrics,
                "changed_prompts": changed,
                "results": results
            },
            f,
            indent=4
        )


if __name__ == "__main__":
    evaluate()