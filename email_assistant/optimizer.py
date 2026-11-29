from langmem import create_multi_prompt_optimizer

from email_assistant.config import OPTIMIZER_MODEL

from email_assistant.memory import (
    get_prompt,
    update_prompt
)


PROMPT_KEYS = {
    "main_agent": "agent_instructions",
    "triage-ignore": "triage_ignore",
    "triage-notify": "triage_notify",
    "triage-respond": "triage_respond"
}


WHEN_TO_UPDATE = {
    "main_agent": (
        "Update when there is feedback on how the agent "
        "should write emails or schedule events."
    ),

    "triage-ignore": (
        "Update when there is feedback on which "
        "emails should be ignored."
    ),

    "triage-notify": (
        "Update when there is feedback on which "
        "emails the user should be notified of."
    ),

    "triage-respond": (
        "Update when there is feedback on which "
        "emails should be responded to."
    )
}


def build_prompts(store, user_id):

    prompts = []

    for name, key in PROMPT_KEYS.items():

        prompts.append(
            {
                "name": name,

                "prompt": get_prompt(
                    store, user_id, key
                ),

                "update_instructions": (
                    "Keep the instructions short and to the point."
                ),

                "when_to_update": WHEN_TO_UPDATE[name]
            }
        )

    return prompts


def update_from_feedback(
    store,
    user_id,
    messages,
    feedback
):

    # 1. Prepare feedback
    conversations = [
        (messages, feedback)
    ]

    # 2. Retrieve existing prompts
    prompts = build_prompts(store, user_id)

    # 3. Create optimizer
    optimizer = create_multi_prompt_optimizer(
        OPTIMIZER_MODEL,
        kind="prompt_memory"
    )

    # 4. Optimize prompts
    updated = optimizer.invoke(
        {
            "trajectories": conversations,
            "prompts": prompts
        }
    )

    # 5. Record original prompts
    old_prompts = {}

    for p in prompts:
        old_prompts[p["name"]] = p["prompt"]

    # 6. Save changed prompts
    changed = []

    for updated_prompt in updated:

        name = updated_prompt["name"]

        new_prompt = updated_prompt["prompt"]

        if new_prompt != old_prompts[name]:

            key = PROMPT_KEYS[name]

            update_prompt(
                store,
                user_id,
                key,
                new_prompt
            )

            changed.append(name)

            print(f"Updated {name}")

    return changed