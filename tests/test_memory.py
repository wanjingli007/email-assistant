from langgraph.store.memory import InMemoryStore

from email_assistant.memory import (
    get_prompt,
    update_prompt,
    save_example,
    DEFAULT_PROMPTS
)


# Test 1: Initialize procedural memory
def test_default_prompt():

    store = InMemoryStore()

    result = get_prompt(
        store,
        "jas01",
        "triage_ignore"
    )

    assert result == DEFAULT_PROMPTS["triage_ignore"]


# Test 2: Update procedural memory
def test_update_prompt():

    store = InMemoryStore()

    update_prompt(
        store,
        "jas01",
        "triage_ignore",
        "Ignore emails from Alice Jones."
    )

    result = get_prompt(
        store,
        "jas01",
        "triage_ignore"
    )

    assert result == "Ignore emails from Alice Jones."


# Test 3: User memory isolation
def test_user_isolation():

    store = InMemoryStore()

    update_prompt(
        store,
        "jas01",
        "triage_ignore",
        "Ignore emails from Alice Jones."
    )

    result = get_prompt(
        store,
        "bob",
        "triage_ignore"
    )

    assert result == DEFAULT_PROMPTS["triage_ignore"]


# Test 4: Save episodic memory
def test_save_example():

    store = InMemoryStore()

    email = {
        "author": "Professor Zhao",
        "to": "Jasmine Li",
        "subject": "Research meeting",
        "email_thread": "Can we meet on Friday?"
    }

    save_example(
        store,
        "jas01",
        email,
        "respond"
    )

    examples = store.search(
        ("email_assistant", "jas01", "examples")
    )

    assert len(examples) == 1
    assert examples[0].value["email"] == email
    assert examples[0].value["label"] == "respond"