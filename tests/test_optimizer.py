from unittest.mock import Mock

from langgraph.store.memory import InMemoryStore

import email_assistant.optimizer as opt

from email_assistant.memory import get_prompt


# Test 1: Build prompts
def test_build_prompts():

    store = InMemoryStore()

    prompts = opt.build_prompts(store, "jas01")

    assert len(prompts) == 4

    names = [p["name"] for p in prompts]

    assert "main_agent" in names
    assert "triage-ignore" in names
    assert "triage-notify" in names
    assert "triage-respond" in names


# Test 2: Update memory from feedback
def test_update_from_feedback(monkeypatch):

    store = InMemoryStore()

    prompts = opt.build_prompts(store, "jas01")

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

    changed = opt.update_from_feedback(
        store=store,
        user_id="jas01",
        messages=[],
        feedback="Ignore emails from Alice Jones."
    )

    assert changed == ["triage-ignore"]

    result = get_prompt(store, "jas01", "triage_ignore")

    assert "Ignore emails from Alice Jones." in result


# Test 3: No unnecessary updates
def test_no_update(monkeypatch):

    store = InMemoryStore()

    prompts = opt.build_prompts(store, "jas01")

    mock_optimizer = Mock()
    mock_optimizer.invoke.return_value = prompts

    monkeypatch.setattr(
        opt,
        "create_multi_prompt_optimizer",
        Mock(return_value=mock_optimizer)
    )

    mock_update = Mock()

    monkeypatch.setattr(
        opt,
        "update_prompt",
        mock_update
    )

    changed = opt.update_from_feedback(
        store=store,
        user_id="jas01",
        messages=[],
        feedback="Everything is fine."
    )

    assert changed == []

    mock_update.assert_not_called()