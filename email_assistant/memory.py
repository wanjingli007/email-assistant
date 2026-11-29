import uuid

from langgraph.store.memory import InMemoryStore

from email_assistant.config import EMBEDDING_MODEL
from email_assistant.prompts import prompt_instructions

import os
from contextlib import contextmanager
from langgraph.store.postgres import PostgresStore


# Default procedural memory
DEFAULT_PROMPTS = {
    "triage_ignore": (
        prompt_instructions["triage_rules"]["ignore"]
    ),

    "triage_notify": (
        prompt_instructions["triage_rules"]["notify"]
    ),

    "triage_respond": (
        prompt_instructions["triage_rules"]["respond"]
    ),

    "agent_instructions": (
        prompt_instructions["agent_instructions"]
    )
}


def create_store():
    return InMemoryStore(
        index={"embed": EMBEDDING_MODEL}
    )

@contextmanager
def create_persistent_store():

    with PostgresStore.from_conn_string(
        os.environ["DATABASE_URL"],
        index={
            "dims": 1536,
            "embed": EMBEDDING_MODEL
        }
    ) as store:

        store.setup()

        yield store

# Read procedural memory
def get_prompt(store, user_id, key):

    namespace = (user_id,)

    result = store.get(namespace, key)

    if result is None:

        prompt = DEFAULT_PROMPTS[key]

        store.put(
            namespace,
            key,
            {"prompt": prompt}
        )

    else:
        prompt = result.value["prompt"]

    return prompt


# Update procedural memory
def update_prompt(store, user_id, key, prompt):

    store.put(
        (user_id,),
        key,
        {"prompt": prompt}
    )


# Retrieve episodic memory
def search_examples(store, user_id, email):

    namespace = (
        "email_assistant",
        user_id,
        "examples"
    )

    examples = store.search(
        namespace,
        query=str({"email": email})
    )

    return examples


# Save episodic memory
def save_example(store, user_id, email, label):

    namespace = (
        "email_assistant",
        user_id,
        "examples"
    )

    store.put(
        namespace,
        str(uuid.uuid4()),
        {
            "email": email,
            "label": label
        }
    )