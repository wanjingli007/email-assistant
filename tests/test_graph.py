from unittest.mock import Mock

from langchain_core.messages import AIMessage
from langgraph.store.memory import InMemoryStore

import email_assistant.graph as graph
import email_assistant.triage as triage
import email_assistant.optimizer as opt

from email_assistant.memory import get_prompt


def test_feedback_workflow(monkeypatch):

    store = InMemoryStore()

    user_id = "jas01"

    config = {
        "configurable": {
            "langgraph_user_id": user_id
        }
    }

    email = {
        "author": "Alice Jones",
        "to": "Jasmine Li",
        "subject": "Quick question",
        "email_thread": "Can you help me?"
    }

    # 1. Mock LLM classification
    def fake_classify(messages):

        system_prompt = messages[0]["content"]

        if "Ignore emails from Alice Jones." in system_prompt:
            classification = "ignore"
        else:
            classification = "respond"

        return triage.Router(
            reasoning="Mock classification",
            classification=classification
        )

    mock_router = Mock()
    mock_router.invoke.side_effect = fake_classify

    monkeypatch.setattr(
        triage,
        "llm_router",
        mock_router
    )

    # 2. Skip vector retrieval
    monkeypatch.setattr(
        triage,
        "search_examples",
        lambda *args: []
    )

    # 3. Mock response agent
    def fake_response_agent(state):
        return {
            "messages": [
                AIMessage(content="Mock email reply")
            ]
        }

    monkeypatch.setattr(
        graph,
        "build_response_agent",
        lambda store: fake_response_agent
    )

    # 4. Build the real graph
    email_agent = graph.build_graph(store)

    # 5. First execution
    response = email_agent.invoke(
        {"email_input": email},
        config=config
    )

    assert response["classification"] == "respond"

    assert response["messages"][-1].content == "Mock email reply"

    # 6. Prepare mock optimizer output
    prompts = opt.build_prompts(store, user_id)

    updated = []

    for p in prompts:

        new_p = p.copy()

        if p["name"] == "triage-ignore":
            new_p["prompt"] += " Ignore emails from Alice Jones."

        updated.append(new_p)

    mock_optimizer = Mock()
    mock_optimizer.invoke.return_value = updated

    monkeypatch.setattr(
        opt,
        "create_multi_prompt_optimizer",
        Mock(return_value=mock_optimizer)
    )

    # 7. Update procedural memory
    changed = opt.update_from_feedback(
        store=store,
        user_id=user_id,
        messages=response["messages"],
        feedback="Ignore emails from Alice Jones."
    )

    assert changed == ["triage-ignore"]

    assert "Ignore emails from Alice Jones." in get_prompt(
        store, user_id, "triage_ignore"
    )

    # 8. Second execution
    response = email_agent.invoke(
        {"email_input": email},
        config=config
    )

    assert response["classification"] == "ignore"

    assert response.get("messages", []) == []

    assert mock_router.invoke.call_count == 2