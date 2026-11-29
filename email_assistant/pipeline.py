import time

from datetime import datetime, timezone

from googleapiclient.errors import HttpError

from email_assistant.gmail import (
    get_gmail_service,
    get_mailbox_profile,
    get_recent_messages,
    get_new_messages,
    get_email
)

from email_assistant.preprocessing import prepare_for_triage
from email_assistant.memory import create_persistent_store
from email_assistant.triage import triage_router
from email_assistant.digest import save_digest


def run_pipeline():

    # 1. Connect to Gmail
    service = get_gmail_service()

    started_at = int(time.time())

    profile = get_mailbox_profile(service)

    email_address = profile["emailAddress"]
    user_id = email_address.encode("utf-8").hex()

    config = {
        "configurable": {
            "langgraph_user_id": user_id
        }
    }

    # Separate namespaces
    sync_namespace = (
        "gmail_digest",
        user_id,
        "sync"
    )

    records_namespace = (
        "gmail_digest",
        user_id,
        "records"
    )

    with create_persistent_store() as store:

        # 2. Load synchronization state
        saved = store.get(
            sync_namespace,
            "checkpoint"
        )

        if saved is None:

            checkpoint = {
                "history_id": None,
                "since": started_at - 86400
            }

            store.put(
                sync_namespace,
                "checkpoint",
                checkpoint,
                index=False
            )

        else:
            checkpoint = saved.value

        history_id = checkpoint["history_id"]

        batch_id = str(
            history_id or checkpoint["since"]
        )

        # 3. Retrieve new emails
        if history_id is None:

            print("First sync: fetching recent emails.")

            message_ids = get_recent_messages(
                service,
                checkpoint["since"]
            )

            new_history_id = profile["historyId"]

        else:

            print("Fetching new emails...")

            try:

                message_ids, new_history_id = (
                    get_new_messages(
                        service,
                        history_id
                    )
                )

            except HttpError as e:

                if e.resp.status != 404:
                    raise

                print("History expired. Resyncing inbox.")

                message_ids = get_recent_messages(
                    service,
                    checkpoint["since"] - 60
                )

                new_history_id = profile["historyId"]

        print(f"Found {len(message_ids)} candidate emails.")

        records = []

        # 4. Process each email
        for message_id in message_ids:

            existing = store.get(
                records_namespace,
                message_id
            )

            # Deduplication
            if existing is not None:

                if existing.value["batch_id"] == batch_id:
                    records.append(existing.value)

                continue

            # Retrieve email
            try:

                email = get_email(
                    service,
                    message_id
                )

            except HttpError as e:

                if e.resp.status == 404:
                    continue

                raise

            # Preprocessing
            email["email_thread"] = prepare_for_triage(
                email["email_thread"]
            )

            state = {
                "email_input": email,
                "messages": []
            }

            # 5. Classify email
            result = triage_router(
                state,
                config,
                store
            )

            classification = result.update[
                "classification"
            ]

            # 6. Create processing record
            record = {
                "message_id": message_id,
                "batch_id": batch_id,
                "author": email["author"],
                "subject": email["subject"],
                "classification": classification,
                "preview": email["email_thread"][:300]
                if classification != "ignore"
                else "",
                "processed_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            # 7. Save to PostgreSQL
            store.put(
                records_namespace,
                message_id,
                record,
                index=False
            )

            records.append(record)

            print(
                f"{classification.upper()} | "
                f"{email['subject']}"
            )

        # 8. Generate local digest
        output_path = save_digest(records)

        # 9. Update synchronization checkpoint
        store.put(
            sync_namespace,
            "checkpoint",
            {
                "history_id": new_history_id,
                "since": started_at
            },
            index=False
        )

    print("\n--- Daily Digest Completed ---")
    print(f"Processed emails: {len(records)}")
    print(f"Report saved to: {output_path}")

    return records