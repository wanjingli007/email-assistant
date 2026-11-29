# Email Intelligence

**A personalized AI agent with long-term memory, human-in-the-loop learning, and real Gmail integration.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent%20Workflow-1C3C3C)
![LangMem](https://img.shields.io/badge/LangMem-Adaptive%20Memory-6366F1)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-pgvector-4169E1?logo=postgresql&logoColor=white)
![Gmail](https://img.shields.io/badge/Gmail-Read--only-EA4335?logo=gmail&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)

[Product Demo](#product-demo) · [Architecture](#system-architecture) · [Evaluation](#evaluation--optimization) · [Quick Start](#quick-start)

## Overview

Most email classifiers make decisions using static rules or one-off prompts. Email Intelligence explores a different approach: **an agent that remembers user preferences, retrieves relevant experiences, and adapts its behavior through explicit feedback.**

The project brings together agent orchestration, persistent memory, real-world API integration, and quantitative evaluation in a local email management application.

| **3** | **11/11** | **20** | **11/12 → 12/12** |
| :---: | :---: | :---: | :---: |
| Long-term memory types | Automated tests passed | Real emails processed in initial batch | Fact recall with guided retrieval |

## Product Demo

<p align="center">
  <img src="docs/screencapture.png" alt="Email Intelligence dashboard" width="900">
</p>

The local dashboard organizes emails into three actionable categories:

- **Ignore** — irrelevant or low-priority messages.
- **Notify** — important information that does not require a reply.
- **Respond** — messages that need attention or a response.

Users can browse classification history, search and filter emails, synchronize new messages, and review local email digests. An optional desktop launcher provides a dedicated application window on macOS.

### Human-in-the-loop learning

The latest implementation connects the dashboard to the agent's memory layer through two explicit feedback mechanisms:

```mermaid
flowchart LR
    A[AI classification] --> B[User correction]
    B --> C[Updated email record]
    B --> D[Learn from example]
    E[Explicit user preference] --> F[LangMem optimizer]
    D --> G[(Episodic memory)]
    F --> H[(Procedural memory)]
    G --> I[Future classification]
    H --> I
```

For example, a user can correct an AI internship announcement from **Ignore** to **Notify**, save that example for future retrieval, or explicitly teach the agent to prioritize similar opportunities.

A one-off correction and a general preference update are separate operations, giving the user control over what the agent learns. The memory mechanisms have been evaluated independently; end-to-end validation of the newly integrated dashboard feedback path is pending.

## System Architecture

<p align="center">
  <img src="docs/architecture.svg" alt="Email Intelligence system architecture" width="950">
</p>

| Layer | Engineering approach |
| --- | --- |
| Data ingestion | Gmail API, OAuth 2.0, MIME parsing, text preprocessing |
| Agent orchestration | LangGraph, structured LLM outputs, conditional routing, tool calling |
| Memory & learning | LangMem, embedding retrieval, few-shot examples, feedback-driven rule updates |
| Persistence | PostgreSQL / pgvector, user-specific namespaces, synchronization checkpoints, message-ID deduplication |
| Application | Streamlit dashboard, local digests, CLI scheduling, PyWebView desktop launcher |
| Evaluation | Controlled comparisons, failure analysis, latency measurement, automated testing |

The live Gmail pipeline performs classification and reporting. The separate LangGraph response-agent workflow uses semantic memory and mock response tools; it does not automatically send real emails.

### Three types of long-term memory

| Memory | What it remembers | How it is used |
| --- | --- | --- |
| **Semantic** | Facts and user knowledge | Retrieve relevant information for response generation |
| **Episodic** | Previous emails and their corrected labels | Retrieve similar examples to inform future classification |
| **Procedural** | User preferences and behavior rules | Update instructions through explicit feedback and prompt optimization |

Memory persists across application sessions rather than relying solely on conversation context.

## Evaluation & Optimization

The project evaluates memory effectiveness separately from the product demo, using synthetic tasks with known expected labels or facts.

| Experiment | Before | After | Evaluation size |
| --- | ---: | ---: | --- |
| [Procedural preference adherence](evaluation/procedural_results.json) | 0% | **100%** | 4 target cases |
| Procedural control-case accuracy | 100% | **100%** | 4 control cases |
| [Episodic preference adherence](evaluation/episodic_results.json) | 0% | **25%** | 4 target cases |
| Episodic overall accuracy | 50% | **62.5%** | 8 cases |
| [Semantic fact recall](evaluation/semantic_results.json) | 0% | **75%** | 4 factual tasks |

The procedural experiment achieved the requested change on all four target cases while preserving performance on the four control cases. Episodic retrieval generalized less reliably, revealing a limitation of relying on a small set of examples.

### Case study: improving retrieval reliability

**Problem.** The semantic-memory agent occasionally generated a response without invoking its memory search tool, even when the required fact was stored.

**Intervention.** Introduce explicit retrieval guidance and compare it with autonomous tool selection across four synthetic tasks repeated three times per strategy.

| Metric | Autonomous retrieval | Guided retrieval |
| --- | ---: | ---: |
| Fact recall | 91.67% (11/12) | **100% (12/12)** |
| Search tool call rate | 91.67% | **100%** |
| Retrieval hit rate | 91.67% | **100%** |
| Mean latency | 3.47 s | **3.25 s** |

The observed failure was a tool-selection error rather than a failed search. Explicit guidance eliminated that error in this small comparison, without increasing the observed average latency.

[Experiment code](evaluation/run_retrieval_comparison.py) · [Detailed results](evaluation/retrieval_comparison_results.json) · [All evaluations](evaluation/)

> These are exploratory, small-scale synthetic experiments, not production accuracy estimates. Fact recall uses keyword matching, and the repeated trials do not establish statistical significance. The 20 real emails demonstrate integration, not measured classification accuracy.

## Engineering Highlights

- **Real-world integration:** connected an authorized Gmail account and processed an initial batch of 20 real emails with local digest generation.
- **Incremental data processing:** implemented Gmail History API synchronization, persisted checkpoints, deduplication and an expired-history recovery path.
- **Persistent memory:** migrated from in-memory prototypes to PostgreSQL-backed storage and verified persistence across Python processes.
- **Reliability & testing:** 11 automated tests passed, covering memory operations, routing, optimization and graph integration using mocked model behavior.
- **Product delivery:** transformed notebook prototypes into a modular application with a dashboard, desktop launcher and a newly integrated feedback interface.

## Getting Started

### Prerequisites

- Python 3.12
- PostgreSQL with the pgvector extension available
- An OpenAI API key
- A personal Gmail test account and a Google Cloud project with Gmail API enabled

### 1. Install dependencies

```bash
git clone https://github.com/wanjingli007/email-assistant.git
cd email-assistant
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2. Configure the database

With a local PostgreSQL server running and a database role that has the necessary permissions:

```bash
createdb email_assistant
psql -d email_assistant -c 'CREATE EXTENSION IF NOT EXISTS vector;'
```

Create a local `.env` file (copy `.env.example` if available):

```dotenv
OPENAI_API_KEY=your_openai_api_key
DATABASE_URL=postgresql://your_db_user@localhost:5432/email_assistant
```

Adjust the connection URL for your local PostgreSQL user, password, host, and port. The persistent store initializes its required tables on startup. Never commit actual credentials.

### 3. Configure Gmail OAuth

1. Create a project in [Google Cloud Console](https://console.cloud.google.com/).
2. Enable the [Gmail API](https://console.cloud.google.com/apis/library/gmail.googleapis.com).
3. Configure Google Auth Platform and add your account as a test user if the app is in testing mode.
4. Create a **Desktop app** OAuth client and download its JSON credentials.
5. Save the file as `credentials.json` in the project root.

The application requests the `gmail.readonly` scope. On the first run, browser-based authorization creates `token.json` locally. If the token expires or is revoked, reauthorization may be required.

For more details, see the [official Gmail API Python quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python).

### 4. Run the application

Test the Gmail connection and local parsing:

```bash
python test_gmail.py
```

Run a single batch (first run retrieves approximately the last 24 hours; subsequent runs use incremental history):

```bash
python run_gmail.py
```

The report is saved to `reports/latest.txt`. On macOS, open it with:

```bash
open reports/latest.txt
```

Run at a specified time each day (Singapore time):

```bash
python run_gmail.py --daily 20:00
```

The CLI scheduler waits locally without polling Gmail during the waiting period. It requires the Python process and computer to remain available.

### 5. Dashboard and desktop launcher

These interfaces are included as local development features; full runtime validation is pending.

```bash
python -m streamlit run app.py --server.address 127.0.0.1
```

Open `http://127.0.0.1:8501` to browse classification records, filter emails, and trigger a manual sync.

The optional PyWebView launcher embeds Streamlit in a desktop window:

```bash
python desktop.py
```

On macOS, an Automator application can launch this script with the project's virtual-environment Python interpreter. It is not a standalone distributable app.

## Reproduce the Experiments

The following commands use synthetic data. They invoke external model APIs and may incur API charges.

```bash
python -m evaluation.run_baseline
python -m evaluation.run_procedural
python -m evaluation.run_episodic
python -m evaluation.run_semantic
```

Run the automated tests separately:

```bash
python -m pytest tests/ -v
```

The `tests/` suite uses mocks for external inference. The root-level `test_gmail.py` is a manual integration smoke test that accesses an authorized Gmail account; it is not part of the mocked unit-test suite.

## Project Status & Privacy

This is a local, single-user MVP. Gmail access is read-only; no real emails are automatically sent or modified. Model inference and embeddings use external APIs, so the application is not fully offline. Use a test mailbox and avoid sensitive email content. Full end-to-end feedback, scheduling, restart recovery and desktop packaging still require broader validation; the project does not claim production-grade security or deployment readiness.

## Acknowledgements

The initial email-agent workflow and memory concepts are adapted from DeepLearning.AI's [Long-Term Agentic Memory with LangGraph](https://www.deeplearning.ai/short-courses/long-term-agentic-memory-with-langgraph/) course.

This project extends the course prototype with modular application development, custom memory evaluations and retrieval-policy experiments, automated tests, Gmail OAuth integration, PostgreSQL persistence, incremental synchronization, and a local product interface. AI coding assistance was used during implementation and documentation.
