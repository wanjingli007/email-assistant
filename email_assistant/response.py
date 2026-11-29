from langgraph.prebuilt import create_react_agent

from email_assistant.config import (
    profile,
    RESPONSE_MODEL
)

from email_assistant.prompts import (
    agent_system_prompt_memory
)

from email_assistant.memory import get_prompt
from email_assistant.tools import tools


def create_prompt(state, config, store):

    user_id = config["configurable"]["langgraph_user_id"]

    prompt = get_prompt(
        store,
        user_id,
        "agent_instructions"
    )

    return [
        {
            "role": "system",
            "content": agent_system_prompt_memory.format(
                instructions=prompt,
                **profile
            )
        }
    ] + state["messages"]


def build_response_agent(store):

    return create_react_agent(
        RESPONSE_MODEL,
        tools=tools,
        prompt=create_prompt,
        store=store
    )