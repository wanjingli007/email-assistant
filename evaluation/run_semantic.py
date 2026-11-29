import json
import time
import uuid

from pathlib import Path

from email_assistant.memory import create_store
from email_assistant.response import build_response_agent

from email_assistant.memory import (
    create_store,
    get_prompt,
    update_prompt
)


# Semantic memories
MEMORIES = [
    "Jasmine's capstone project code is ORION-472.",
    "Jasmine's research meeting room is N4-B2-17.",
    "Jasmine's project database is named atlas_research.",
    "Jasmine's experiment dataset version is DATA-V3.2."
]


# Evaluation dataset
TEST_CASES = [
    (
        "Project code",
        "Could you confirm your capstone project code?",
        "ORION-472"
    ),
    (
        "Meeting location",
        "Which room are we meeting in for the research meeting?",
        "N4-B2-17"
    ),
    (
        "Database information",
        "What is the name of your project database?",
        "atlas_research"
    ),
    (
        "Dataset version",
        "Which version of the experimental dataset are you using?",
        "DATA-V3.2"
    )
]


# 1. Initialize semantic memory
def seed_memory(store, user_id):

    namespace = (
        "email_assistant",
        user_id,
        "collection"
    )

    for fact in MEMORIES:

        store.put(
            namespace,
            str(uuid.uuid4()),
            {"content": fact}
        )


# 2. Run response agent
def run_agent(subject, content, expected, use_memory, guided_retrieval=False):

    user_id = "benchmark_user"

    config = {
        "configurable": {
            "langgraph_user_id": user_id
        }
    }

    # Independent store for each test
    store = create_store()

    if use_memory:
        seed_memory(store, user_id)

    if guided_retrieval:

        old_prompt = get_prompt(
            store,
            user_id,
            "agent_instructions"
        )

        new_prompt = old_prompt + (
            "\nBefore replying to emails that ask about "
            "the user's personal, academic, or project-specific "
            "information, always use search_memory to retrieve "
            "relevant facts. Do not assume or invent missing facts."
        )

        update_prompt(
            store,
            user_id,
            "agent_instructions",
            new_prompt
        )

    agent = build_response_agent(store)

    email = {
        "author": "Professor Zhao <zhao@example.com>",
        "to": "Jasmine Li",
        "subject": subject,
        "email_thread": content
    }

    start = time.perf_counter()

    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        f"Respond to the email {email}. "
                        "If you do not know a fact, "
                        "do not invent it."
                    )
                }
            ]
        },
        config=config
    )

    latency = time.perf_counter() - start

    # 3. Inspect execution trajectory
    tool_calls = []
    email_content = ""
    retrieval_hit = False

    for message in response["messages"]:

        # Inspect AI tool calls
        for call in getattr(message, "tool_calls", []):

            tool_calls.append(call["name"])

            if call["name"] == "write_email":

                email_content = call["args"]["content"]

        # Inspect memory search results
        if (
            message.type == "tool"
            and message.name == "search_memory"
        ):

            if expected.lower() in str(message.content).lower():
                retrieval_hit = True

    # 4. Check whether the expected fact is used
    correct = expected.lower() in email_content.lower()

    return {
        "subject": subject,
        "expected": expected,
        "email_content": email_content,
        "correct": correct,
        "searched_memory": "search_memory" in tool_calls,
        "retrieval_hit": retrieval_hit,
        "tool_calls": tool_calls,
        "latency": latency
    }


def evaluate():

    results = {
        "baseline": [],
        "semantic": []
    }

    # 5. Run both experiments
    for subject, content, expected in TEST_CASES:

        print(f"\n--- {subject} ---")

        for mode in ["baseline", "semantic"]:

            result = run_agent(
                subject,
                content,
                expected,
                use_memory=(mode == "semantic")
            )

            results[mode].append(result)

            print(f"\nMode: {mode}")
            print(f"Correct: {result['correct']}")
            print(f"Tools: {result['tool_calls']}")
            print(f"Retrieval hit: {result['retrieval_hit']}")
            print(f"Reply: {result['email_content']}")
            print(f"Latency: {result['latency']:.2f}s")

    # 6. Calculate metrics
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

    # 7. Print metrics
    print("\n--- Evaluation Results ---")

    for mode, scores in metrics.items():

        print(f"\n{mode.upper()}")

        for name, value in scores.items():

            if name == "average_latency":
                print(f"{name}: {value:.2f}s")
            else:
                print(f"{name}: {value:.2%}")

    # 8. Save results
    output_path = (
        Path(__file__).parent / "semantic_results.json"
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