from langgraph.graph import StateGraph, START

from email_assistant.state import State
from email_assistant.triage import triage_router
from email_assistant.response import build_response_agent


def build_graph(store):

    response_agent = build_response_agent(store)

    graph = StateGraph(State)

    graph.add_node(
        "triage_router",
        triage_router
    )

    graph.add_node(
        "response_agent",
        response_agent
    )

    graph.add_edge(
        START,
        "triage_router"
    )

    return graph.compile(
        store=store
    )