from typing_extensions import (
    TypedDict,
    Annotated,
    Literal,
    NotRequired
)

from langgraph.graph import add_messages


class State(TypedDict):
    email_input: dict

    messages: Annotated[list, add_messages]

    classification: NotRequired[
        Literal["ignore", "notify", "respond"]
    ]