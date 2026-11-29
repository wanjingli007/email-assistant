from graphviz import Digraph
from pathlib import Path


OUTPUT_DIR = Path(__file__).resolve().parent

dot = Digraph(
    "Email Intelligence",
    format="svg"
)

# Global settings
dot.attr(
    rankdir="TB",
    bgcolor="white",
    pad="0.4",
    nodesep="0.4",
    ranksep="0.6",
    splines="ortho",
    fontname="Helvetica"
)

dot.attr(
    "node",
    shape="box",
    style="rounded,filled",
    fontname="Helvetica",
    fontsize="12",
    margin="0.25,0.15",
    color="#CBD5E1",
    fontcolor="#1E293B"
)

dot.attr(
    "edge",
    color="#94A3B8",
    arrowsize="0.7"
)


# 1. Data ingestion
with dot.subgraph(name="cluster_ingestion") as c:

    c.attr(
        label="DATA INGESTION",
        style="rounded,filled",
        color="#BFDBFE",
        fillcolor="#EFF6FF"
    )

    c.node("gmail", "Gmail API\nOAuth 2.0",
           fillcolor="#DBEAFE")

    c.node("sync", "Incremental Synchronization\nHistory ID & Deduplication",
           fillcolor="#DBEAFE")

    c.node("preprocess", "Email Preprocessing\nMIME Parsing & Text Cleaning",
           fillcolor="#DBEAFE")

    c.edge("gmail", "sync")
    c.edge("sync", "preprocess")


# 2. Agent workflow
with dot.subgraph(name="cluster_agent") as c:

    c.attr(
        label="AGENT WORKFLOW",
        style="rounded,filled",
        color="#C4B5FD",
        fillcolor="#F5F3FF"
    )

    c.node("triage", "LangGraph Triage Router\nGPT-4o-mini",
           fillcolor="#DDD6FE")

    c.node("ignore", "IGNORE",
           fillcolor="#E2E8F0")

    c.node("notify", "NOTIFY",
           fillcolor="#BFDBFE")

    c.node("respond", "RESPOND",
           fillcolor="#BBF7D0")

    c.node("response", "Response Agent\nTool Calling",
           fillcolor="#DDD6FE")

    c.edge("triage", "ignore")
    c.edge("triage", "notify")
    c.edge("triage", "respond")

    c.edge(
        "respond",
        "response",
        style="dashed"
    )


# 3. Long-term memory
with dot.subgraph(name="cluster_memory") as c:

    c.attr(
        label="LONG-TERM MEMORY",
        style="rounded,filled",
        color="#A7F3D0",
        fillcolor="#ECFDF5"
    )

    c.node("semantic",
           "Semantic Memory\nFact Retrieval",
           fillcolor="#D1FAE5")

    c.node("episodic",
           "Episodic Memory\nHistorical Examples",
           fillcolor="#D1FAE5")

    c.node("procedural",
           "Procedural Memory\nAdaptive Rules",
           fillcolor="#D1FAE5")

    c.node("optimizer",
           "LangMem Optimizer\nFeedback Learning",
           fillcolor="#A7F3D0")

    c.node("postgres",
           "PostgreSQL / pgvector\nPersistent Storage",
           shape="cylinder",
           fillcolor="#6EE7B7")

    c.edge("semantic", "postgres", dir="both")
    c.edge("episodic", "postgres", dir="both")
    c.edge("procedural", "postgres", dir="both")
    c.edge("optimizer", "procedural")


# 4. Application layer
with dot.subgraph(name="cluster_application") as c:

    c.attr(
        label="APPLICATION LAYER",
        style="rounded,filled",
        color="#FED7AA",
        fillcolor="#FFF7ED"
    )

    c.node("records",
           "Classification Records",
           fillcolor="#FFEDD5")

    c.node("digest",
           "Local Daily Digest",
           fillcolor="#FFEDD5")

    c.node("dashboard",
           "Streamlit Dashboard",
           fillcolor="#FFEDD5")

    c.node("scheduler",
           "Daily Scheduler",
           fillcolor="#FFEDD5")

    c.edge("records", "digest")
    c.edge("records", "dashboard")


# 5. Evaluation
with dot.subgraph(name="cluster_evaluation") as c:

    c.attr(
        label="EVALUATION & TESTING",
        style="rounded,filled",
        color="#FBCFE8",
        fillcolor="#FDF2F8"
    )

    c.node("benchmark",
           "Memory Benchmark\nControlled Experiments",
           fillcolor="#FCE7F3")

    c.node("metrics",
           "Accuracy / Adaptation\nFact Recall / Latency",
           fillcolor="#FCE7F3")

    c.node("pytest",
           "11 Automated Tests\nUnit & Integration",
           fillcolor="#FCE7F3")

    c.edge("benchmark", "metrics")


# Connect modules
dot.edge("preprocess", "triage")

dot.edge("episodic", "triage")
dot.edge("procedural", "triage")
dot.edge("semantic", "response", dir="both")

dot.edge("ignore", "records")
dot.edge("notify", "records")
dot.edge("respond", "records")

dot.edge("records", "postgres", dir="both")

dot.edge(
    "scheduler",
    "sync",
    style="dashed",
    constraint="false"
)

dot.edge(
    "triage",
    "benchmark",
    style="dashed"
)

dot.edge(
    "response",
    "benchmark",
    style="dashed"
)


# Generate SVG
output = dot.render(
    filename=str(OUTPUT_DIR / "architecture"),
    cleanup=True
)

print(f"Architecture saved to: {output}")