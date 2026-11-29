from pydantic import BaseModel, Field
from typing import Literal

from langchain.chat_models import init_chat_model
from langgraph.types import Command
from langgraph.graph import END

from email_assistant.state import State

from email_assistant.config import (
    profile,
    TRIAGE_MODEL
)

from email_assistant.prompts import (
    triage_system_prompt,
    triage_user_prompt,
    format_few_shot_examples
)

from email_assistant.memory import (
    get_prompt,
    search_examples
)


# Structured output
class Router(BaseModel):

    reasoning: str = Field(
        description="Reasoning behind the classification."
    )

    classification: Literal[
        "ignore", "respond", "notify"
    ]


llm = init_chat_model(TRIAGE_MODEL)

llm_router = llm.with_structured_output(Router)


# Triage node
def triage_router(
    state: State,
    config,
    store
) -> Command[Literal["response_agent", "__end__"]]:

    email = state["email_input"]

    user_id = config["configurable"]["langgraph_user_id"]

    # 1. Retrieve episodic memory
    examples = search_examples(
        store,
        user_id,
        email
    )

    examples = format_few_shot_examples(examples)

    # 2. Retrieve procedural memory
    ignore_prompt = get_prompt(
        store, user_id, "triage_ignore"
    )

    notify_prompt = get_prompt(
        store, user_id, "triage_notify"
    )

    respond_prompt = get_prompt(
        store, user_id, "triage_respond"
    )

    # 3. Construct prompts
    system_prompt = triage_system_prompt.format(
        **profile,
        triage_no=ignore_prompt,
        triage_notify=notify_prompt,
        triage_email=respond_prompt,
        examples=examples
    )

    user_prompt = triage_user_prompt.format(
        **email
    )

    # 4. LLM classification
    result = llm_router.invoke(
        [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ]
    )

    classification = result.classification

    print(f"Classification: {classification.upper()}")

    # 5. Route to next node
    if classification == "respond":

        goto = "response_agent"

        update = {
            "classification": classification,
            "messages": [
                {
                    "role": "user",
                    "content": f"Respond to the email {email}"
                }
            ]
        }

    elif classification in ["ignore", "notify"]:

        goto = END

        update = {
            "classification": classification
        }

    else:
        raise ValueError(
            f"Invalid classification: {classification}"
        )

    return Command(
        goto=goto,
        update=update
    )