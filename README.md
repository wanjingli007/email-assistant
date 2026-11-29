# Email Intelligence

**A personalized email agent with long-term memory, real Gmail integration, and systematic evaluation.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Agent%20Workflow-1C3C3C)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Persistence-4169E1?logo=postgresql&logoColor=white)
![Gmail](https://img.shields.io/badge/Gmail-Read--only-EA4335?logo=gmail&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit&logoColor=white)
![Tests](https://img.shields.io/badge/Initial%20tests-11%20passed-2EA44F)

Email Intelligence is a local-first email assistant that classifies incoming emails into **Ignore**, **Notify**, and **Respond**, learns user preferences through multiple memory mechanisms, and produces a local daily digest. It combines an LLM-based agent with a persistent database, incremental mailbox synchronization, and an evaluation framework for analyzing memory effectiveness and failure modes.

The Gmail integration is read-only: the application does not send, delete, archive, or modify real emails. Model inference and embeddings use external APIs, so local-first does not mean fully offline.

## Key Features

| Component | Description |
| --- | --- |
| Email triage | Structured LLM classification and conditional routing with LangGraph |
| Long-term memory | Semantic fact retrieval, episodic example retrieval, and procedural rule optimization with LangMem |
| Gmail integration | OAuth 2.0, MIME parsing, HTML-to-text conversion, and text normalization |
| Incremental synchronization | Gmail History API, persisted checkpoints, and message-ID-based deduplication |
| Persistent storage | PostgreSQL-backed LangGraph Store with pgvector configuration for semantic retrieval |
| Local digest | Category counts, email subjects, senders, and previews saved locally |
| Evaluation | Controlled memory comparisons, latency measurements, and failure analysis |
| Application interface | Streamlit dashboard, configurable CLI scheduling, and a macOS desktop wrapper (implemented; local validation pending) |

## System Architecture

```mermaid
flowchart TD
    A[Manual run / Daily CLI scheduler] --> B[Gmail API - OAuth 2.0]
    B --> C[Incremental sync and deduplication]
    C --> D[MIME parsing and text preprocessing]
    D --> E[LangGraph triage router]
    P[(PostgreSQL / pgvector)] --> C
    P --> F[Episodic examples and procedural rules]
    F --> E
    E --> G{Classification}
    G --> H[Ignore]
    G --> I[Notify]
    G --> J[Respond]
    H --> K[Classification records]
    I --> K
    J --> K
    K --> P
    K --> L[Local daily digest]
    P --> M[Streamlit dashboard]
    J -. Separate agent workflow .-> N[Response agent and mock tools]
    P -. Semantic memory .-> N
    O[User feedback / LangMem optimizer] -. Updates rules .-> P
```

The solid arrows show the primary classification and reporting path, including the implemented dashboard and scheduling interfaces. The dashed arrows show separately implemented agent capabilities. The Gmail batch pipeline invokes the triage node directly; it does not automatically execute response tools or learn from real email content.

### LangGraph Agent Workflow

![LangGraph agent workflow](docs/agent_workflow.png)

The graph is generated from the compiled LangGraph workflow rather than drawn manually. It shows the routing logic and, when subgraph expansion is enabled, the response agent's internal model/tool loop. This is distinct from the Gmail batch-processing pipeline.

## Long-Term Memory

| Memory type | Stores | Mechanism |
| --- | --- | --- |
| Semantic | User and project facts | Embedding-based retrieval through memory tools |
| Episodic | Historical emails and corrected labels | Similarity search and few-shot examples injected into the triage prompt |
| Procedural | User-specific behavior and classification rules | Feedback-driven prompt optimization with LangMem |

Memory and operational state are separated into user-specific namespaces. Synchronization cursors and classification records use exact-key storage without vector indexing, while searchable memories can use embedding-based retrieval.

## Evaluation and Testing

The evaluation suite uses synthetic emails and known ground-truth labels or facts. The experiments compare default behavior with memory-enabled behavior under small, controlled test conditions.

### Initial Experimental Results

| Experiment | Baseline / before | Memory-enabled / after | Test size |
| --- | ---: | ---: | --- |
| Default triage accuracy | 100% (12/12) | — | 12 emails |
| Procedural preference adherence | 0% (0/4) | 100% (4/4) | 4 target emails |
| Procedural control-case accuracy | 100% (4/4) | 100% (4/4) | 4 control emails |
| Episodic preference adherence | 0% (0/4) | 25% (1/4) | 4 target emails |
| Episodic overall accuracy | 50% (4/8) | 62.5% (5/8) | 8 emails |
| Semantic fact recall | 0% (0/4) | 75% (3/4) | 4 factual tasks |
| Semantic mean latency | 3.03 s | 3.17 s | 4 tasks per condition |

Procedural preference adherence compares both conditions against the **new** preference. It is different from the before/after classification accuracy calculated against each condition's own ground truth.

**Failure analysis:** Episodic memory influenced only one of four target emails, suggesting limited generalization from sparse examples. The failed semantic-memory task did not invoke the search tool, indicating a tool-selection failure rather than an observed retrieval failure. These observations motivate retrieval-policy and memory-utilization experiments.

These are exploratory results from small, synthetic datasets, not production accuracy estimates or evidence of statistical significance. Fact recall is measured using keyword matching; this does not fully establish factual correctness. The measured latencies are sample observations, not service-level guarantees.

### Engineering Validation

- 11 initial automated unit and integration tests passed, covering memory storage, routing, feedback updates, and the feedback-to-routing workflow. External model behavior is mocked in these tests.
- PostgreSQL cross-process persistence was verified by reading a previously stored item from a separate Python process.
- The first real Gmail batch successfully classified and processed 20 emails and generated a local report. The real emails were not manually labeled for an accuracy evaluation.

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

## Project Structure

```text
email-assistant/
├── email_assistant/
│   ├── config.py           # Model and application configuration
│   ├── state.py            # Graph state schema
│   ├── graph.py            # LangGraph workflow
│   ├── triage.py           # Structured email classification
│   ├── response.py         # Response agent and tool calling
│   ├── tools.py            # Mock response tools and memory tools
│   ├── memory.py           # In-memory and persistent stores
│   ├── optimizer.py        # Feedback-driven rule updates
│   ├── prompts.py          # Instructions and few-shot formatting
│   ├── gmail.py            # Gmail OAuth and synchronization
│   ├── preprocessing.py    # MIME text cleanup helpers
│   ├── pipeline.py         # Batch orchestration and deduplication
│   ├── repository.py       # Database access for dashboard
│   └── digest.py           # Local report generation
├── evaluation/             # Synthetic benchmarks and result files
├── tests/                  # Unit and integration tests
├── notebooks/              # Learning and prototyping notebooks
├── docs/                   # Architecture and workflow assets
├── app.py                  # Streamlit dashboard
├── desktop.py              # Optional desktop launcher
├── run_gmail.py            # Batch and daily scheduler entry point
├── test_gmail.py           # Manual Gmail smoke test
├── main.py                 # Memory feedback demonstration
├── requirements.txt
└── README.md
```

## Privacy, Limitations, and Roadmap

- Gmail access is read-only; the response agent's email and calendar tools are mocks.
- The batch pipeline automatically sends candidate email data to external LLM and embedding services during processing. Use a dedicated test mailbox and avoid sensitive content.
- Local reports and database records may contain private information. Credentials, OAuth tokens, database dumps, and real mailbox data must not be committed.
- The first Gmail batch and database persistence are verified. Incremental restart behavior, expired-history recovery, scheduler execution, and the full dashboard/desktop experience require additional testing.
- Current digest previews are text excerpts, not model-generated summaries. An empty batch may replace the latest text report.
- The current implementation is designed for a single local user and single execution process. It does not provide production-grade concurrency, authentication, retry policies, or prompt-injection defenses.
- Planned improvements include dashboard-based feedback learning, robust retrieval policies, more diverse held-out benchmarks, configurable scheduling in the UI, and optional draft generation with human approval.

## Acknowledgements

The core memory concepts and initial email-agent workflow are adapted from DeepLearning.AI's [Long-Term Agentic Memory with LangGraph](https://www.deeplearning.ai/short-courses/long-term-agentic-memory-with-langgraph/) course and the LangGraph/LangMem ecosystem.

This project extends the learning prototype with modular application code, automated testing, independent memory evaluations, Gmail OAuth integration, PostgreSQL persistence, incremental synchronization, and local digest generation. AI coding assistance was used during implementation and documentation. The project is a learning and engineering portfolio project, not a production email service.
