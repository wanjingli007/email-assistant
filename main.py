from email_assistant.memory import (
    create_persistent_store,
    get_prompt
)

from email_assistant.graph import build_graph
from email_assistant.optimizer import update_from_feedback


def run_demo(store):

    # 1. Create agent graph
    email_agent = build_graph(store)

    # 2. Configure user
    user_id = "jas01"

    config = {
        "configurable": {
            "langgraph_user_id": user_id
        }
    }

    # 3. Prepare test email
    email_input = {
        "author": "Alice Jones <alice.jones@example.com>",
        "to": "Jasmine Li <Jasmine@university.edu>",
        "subject": "Quick question about API documentation",
        "email_thread": (
            "Hi Jasmine, urgent issue - your service is down. "
            "Is there a reason why?"
        )
    }

    # 4. First agent execution
    print("\n--- First execution ---")

    response = email_agent.invoke(
        {"email_input": email_input},
        config=config
    )

    print("Classification:", response["classification"])

    for m in response.get("messages", []):
        m.pretty_print()

    # 5. Collect feedback
    if response["classification"] != "respond":
        print("Feedback demo requires an initial response.")
        return

    feedback = "Ignore any emails from Alice Jones."

    # 6. Update procedural memory
    print("\n--- Updating memory ---")

    changed = update_from_feedback(
        store=store,
        user_id=user_id,
        messages=response["messages"],
        feedback=feedback
    )

    print("Changed prompts:", changed)

    print("\nUpdated ignore rule:")

    print(
        get_prompt(
            store,
            user_id,
            "triage_ignore"
        )
    )

    # 7. Run the agent again
    print("\n--- Second execution ---")

    response = email_agent.invoke(
        {"email_input": email_input},
        config=config
    )

    print("Classification:", response["classification"])


def main():

    with create_persistent_store() as store:
        run_demo(store)


if __name__ == "__main__":
    main()