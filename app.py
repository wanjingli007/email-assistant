import streamlit as st

from datetime import datetime
from zoneinfo import ZoneInfo

from email_assistant.gmail import (
    get_gmail_service,
    get_mailbox_profile
)

from email_assistant.repository import (
    load_records,
    load_checkpoint
)

from email_assistant.pipeline import run_pipeline

from email_assistant.feedback import (
    save_correction,
    learn_preference
)

TIMEZONE = ZoneInfo("Asia/Singapore")

CATEGORIES = {
    "respond": "Needs Reply",
    "notify": "Notifications",
    "ignore": "Ignored"
}


# 1. Page configuration
st.set_page_config(
    page_title="Email Intelligence",
    page_icon="📬",
    layout="wide"
)

st.title("📬 Email Intelligence")
st.caption(
    "Personal Email Assistant with Long-term Memory"
)
if "feedback_message" in st.session_state:

    st.success(
        st.session_state.pop("feedback_message")
    )

# 2. Identify current user
if "user_id" not in st.session_state:

    try:

        service = get_gmail_service()

        profile = get_mailbox_profile(service)

        email_address = profile["emailAddress"]

        st.session_state["email_address"] = (
            email_address
        )

        st.session_state["user_id"] = (
            email_address.encode("utf-8").hex()
        )

    except Exception as e:

        st.error(f"Gmail connection failed: {e}")
        st.stop()


user_id = st.session_state["user_id"]


# 3. Sidebar
with st.sidebar:

    st.header("Settings")

    st.caption("Connected account")

    st.text(
        st.session_state["email_address"]
    )

    st.divider()

    st.subheader("Synchronization")

    st.caption(
        "New emails will be processed "
        "using the external LLM API."
    )

    if st.button(
        "Sync new emails",
        type="primary"
    ):

        try:

            with st.spinner(
                "Fetching and classifying emails..."
            ):

                new_records = run_pipeline()

            st.success(
                f"Processed {len(new_records)} emails."
            )

        except Exception as e:

            st.error(f"Sync failed: {e}")

    st.divider()

    if st.button("Refresh dashboard"):
        st.rerun()

    st.caption("Timezone: Asia/Singapore")
    st.caption("Gmail permission: Read-only")


# 4. Load database records
try:

    records = load_records(user_id)

    checkpoint = load_checkpoint(user_id)

except Exception as e:

    st.error(f"Database connection failed: {e}")
    st.stop()


# 5. Display last synchronization time
if checkpoint is not None:

    last_sync = datetime.fromtimestamp(
        checkpoint["since"],
        tz=TIMEZONE
    )

    st.caption(
        "Last sync started: "
        + last_sync.strftime("%Y-%m-%d %H:%M")
    )


if not records:

    st.info(
        "No processed emails yet. "
        "Click Sync new emails to get started."
    )

    st.stop()


# 6. Select report scope
scope = st.radio(
    "Report scope",
    [
        "Latest non-empty batch",
        "All history"
    ],
    horizontal=True
)

if scope == "Latest non-empty batch":

    latest_batch_id = records[0]["batch_id"]

    records = [
        r for r in records
        if r["batch_id"] == latest_batch_id
    ]


# 7. Calculate category counts
respond_count = sum(
    r["classification"] == "respond"
    for r in records
)

notify_count = sum(
    r["classification"] == "notify"
    for r in records
)

ignore_count = sum(
    r["classification"] == "ignore"
    for r in records
)


# 8. Display metrics
col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Emails",
    len(records)
)

col2.metric(
    "Needs Reply",
    respond_count
)

col3.metric(
    "Notifications",
    notify_count
)

col4.metric(
    "Ignored",
    ignore_count
)

st.divider()


# 9. Filter and search
filter_col, search_col = st.columns([1, 2])

with filter_col:

    category = st.selectbox(
        "Classification",
        [
            "All",
            "respond",
            "notify",
            "ignore"
        ]
    )

with search_col:

    search = st.text_input(
        "Search emails",
        placeholder="Search subject or sender..."
    )


filtered_records = records

if category != "All":

    filtered_records = [
        r for r in filtered_records
        if r["classification"] == category
    ]


if search:

    keyword = search.casefold()

    filtered_records = [
        r for r in filtered_records
        if keyword in r["subject"].casefold()
        or keyword in r["author"].casefold()
    ]


# 10. Display email cards
st.subheader("Emails")

st.caption(
    f"Showing {len(filtered_records)} emails"
)

if not filtered_records:

    st.info("No matching emails.")


for i, record in enumerate(
    filtered_records,
    start=1
):

    classification = record["classification"]

    processed_at = datetime.fromisoformat(
        record["processed_at"]
    ).astimezone(TIMEZONE)

    with st.container(border=True):

        left, right = st.columns([4, 1])

        with left:

            st.text(record["subject"])
            st.text(record["author"])

        with right:

            st.write(
                CATEGORIES[classification]
            )

            st.caption(
                processed_at.strftime(
                    "%m-%d %H:%M"
                )
            )

        with st.expander(
            f"View details · Email {i}"
        ):

            st.caption("Email preview")

            st.text(
                record["preview"]
                or "No preview stored."
            )

            st.caption("Classification")

            st.code(classification.upper())

            st.caption("Message ID")

            st.code(record["message_id"])
            
            st.divider()

            st.subheader("Correct Classification")

            message_id = record["message_id"]

            labels = [
                "ignore",
                "notify",
                "respond"
            ]

            new_label = st.selectbox(
                "Correct classification",
                labels,
                index=labels.index(classification),
                format_func=lambda x: CATEGORIES[x],
                key=f"correction_{message_id}"
            )

            learn = st.checkbox(
                "Learn from this example",
                value=False,
                key=f"learn_{message_id}"
            )

            if learn:

                st.caption(
                    "The email example will be stored "
                    "in long-term memory using "
                    "the embedding API."
                )

            if st.button(
                "Save correction",
                key=f"save_{message_id}"
            ):

                try:

                    with st.spinner("Saving feedback..."):

                        save_correction(
                            user_id=user_id,
                            message_id=message_id,
                            new_label=new_label,
                            learn=learn
                        )

                    message = "Classification updated."

                    if learn:
                        message += " Episodic memory saved."

                    st.session_state[
                        "feedback_message"
                    ] = message

                    st.rerun()

                except Exception as e:

                    st.error(f"Feedback failed: {e}")

            st.divider()

            st.subheader("Teach a Preference")

            feedback = st.text_area(
                "How should similar emails be handled?",
                placeholder=(
                    "Always notify me about AI Agent "
                    "internship opportunities."
                ),
                key=f"feedback_{message_id}"
            )

            st.caption(
                "This will use the LLM optimizer "
                "to update future classification rules."
            )

            if st.button(
                "Update long-term rules",
                key=f"rule_{message_id}"
            ):

                try:

                    with st.spinner(
                        "Learning your preference..."
                    ):

                        changed = learn_preference(
                            user_id=user_id,
                            old_label=record.get(
                                "original_classification",
                                classification
                            ),
                            new_label=classification,
                            feedback=feedback
                        )

                    if changed:

                        st.success(
                            "Updated memory rules: "
                            + ", ".join(changed)
                        )

                    else:

                        st.info(
                            "No rules were changed."
                        )

                except Exception as e:

                    st.error(
                        f"Memory update failed: {e}"
                    )