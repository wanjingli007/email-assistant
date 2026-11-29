import pytest

from unittest.mock import Mock

from langgraph.store.memory import InMemoryStore
from langgraph.graph import END

import email_assistant.triage as triage

from email_assistant.memory import update_prompt


@pytest.mark.parametrize(
    "classification, expected_goto",
    [
        ("respond", "response_agent"),
        ("ignore", END),
        ("notify", END)
    ]
)
def test_triage_routing(
    monkeypatch,
    classification,
    expected_goto
):

    store = InMemoryStore()

    state = {
        "email_input": {
            "author": "Professor Zhao",
            "to": "Jasmine Li",
            "subject": "Research meeting",
            "email_thread": "Can we meet on Friday?"
        },
        "messages": []
    }

    config = {
        "configurable": {
            "langgraph_user_id": "jas01"
        }
    }

    # Simulate LLM output
    mock_router = Mock()

    mock_router.invoke.return_value = triage.Router(
        reasoning="Mock classification",
        classification=classification
    )

    # Replace the real LLM router
    monkeypatch.setattr(
        triage,
        "llm_router",
        mock_router
    )

    # Skip semantic retrieval for this unit test
    monkeypatch.setattr(
        triage,
        "search_examples",
        lambda *args: []
    )

    # Execute the real triage function
    result = triage.triage_router(
        state,
        config,
        store
    )

    # Verify routing and state update
    assert result.goto == expected_goto

    assert result.update["classification"] == classification

    if classification == "respond":
        assert len(result.update["messages"]) == 1

    mock_router.invoke.assert_called_once()