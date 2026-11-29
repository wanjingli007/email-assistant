from datetime import datetime, timezone

from langchain_core.messages import (
    HumanMessage,
    AIMessage
)

from email_assistant.gmail import (
    get_gmail_service,
    get_mailbox_profile,
    get_email
)

from email_assistant.preprocessing import prepare_for_triage
from email_assistant.memory import create_persistent_store
from email_assistant.optimizer import update_from_feedback


VALID_LABELS = ["ignore", "notify", "respond"]


def save_correction(
    user_id,
    message_id,
    new_label,
    learn=False
):

    if new_label not in VALID_LABELS:
        raise ValueError("Invalid classification.")

    namespace = (
        "gmail_digest",
        user_id,
        "records"
    )

    with create_persistent_store() as store:

        # 1. Retrieve existing classification
        item = store.get(namespace, message_id)

        if item is None:
            raise ValueError("Email record not found.")

        record = item.value.copy()

        old_label = record["classification"]

        # 2. Save episodic memory if authorized
        if learn:

            service = get_gmail_service()

            profile = get_mailbox_profile(service)

            current_user_id = (
                profile["emailAddress"]
                .encode("utf-8")
                .hex()
            )

            if current_user_id != user_id:
                raise ValueError("Gmail account mismatch.")

            email = get_email(
                service,
                message_id
            )

            email["email_thread"] = prepare_for_triage(
                email["email_thread"]
            )[:400]

            examples_namespace = (
                "email_assistant",
                user_id,
                "examples"
            )

            store.put(
                examples_namespace,
                f"feedback-{message_id}",
                {
                    "email": email,
                    "label": new_label
                }
            )

            if new_label != "ignore":
                record["preview"] = email["email_thread"][:300]

        # 3. Update classification record
        record.setdefault(
            "original_classification",
            old_label
        )

        record["classification"] = new_label

        record["feedback_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        if new_label == "ignore":
            record["preview"] = ""

        store.put(
            namespace,
            message_id,
            record,
            index=False
        )

    return record


def learn_preference(
    user_id,
    old_label,
    new_label,
    feedback
):

    feedback = feedback.strip()

    if not feedback:
        raise ValueError("Feedback cannot be empty.")

    messages = [
        HumanMessage(
            content="Classify an incoming email."
        ),
        AIMessage(
            content=f"Previous classification: {old_label}"
        )
    ]

    instruction = (
        f"The correct classification is {new_label}. "
        f"Future user preference: {feedback}"
    )

    with create_persistent_store() as store:

        changed = update_from_feedback(
            store=store,
            user_id=user_id,
            messages=messages,
            feedback=instruction
        )

    return changed