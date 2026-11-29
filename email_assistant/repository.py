from email_assistant.memory import create_persistent_store


def load_records(user_id):

    namespace = (
        "gmail_digest",
        user_id,
        "records"
    )

    records = []

    limit = 100
    offset = 0

    with create_persistent_store() as store:

        while True:

            items = store.search(
                namespace,
                limit=limit,
                offset=offset
            )

            for item in items:
                records.append(item.value)

            if len(items) < limit:
                break

            offset += limit

    records.sort(
        key=lambda r: r["processed_at"],
        reverse=True
    )

    return records


def load_checkpoint(user_id):

    namespace = (
        "gmail_digest",
        user_id,
        "sync"
    )

    with create_persistent_store() as store:

        item = store.get(
            namespace,
            "checkpoint"
        )

        if item is None:
            return None

        return item.value