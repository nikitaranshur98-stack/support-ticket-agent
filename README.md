# Support Ticket Resolution Agent

[![Live Demo](https://img.shields.io/badge/Live_Demo-Streamlit_App-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://nikita-support-agent.streamlit.app/)
[![Portfolio](https://img.shields.io/badge/Portfolio-Nikita_Ranshur-38BDF8?style=for-the-badge)](https://nikitaranshur98-stack.github.io/)

A LangGraph workflow that triages customer support tickets, drafts replies grounded in order data and a policy knowledge base, and pauses for human approval before any refund.

## What it does
![Approval inbox](docs/approval-inbox.png)
- **Guard:** masks emails, phone numbers, and card numbers before anything is stored or sent to a model, and escalates tickets that try to give instructions to the AI.
- **Classifier:** labels each ticket (billing, refund, technical, other) and its priority, using structured LLM output.
- **Routing in code:** conditional edges send each ticket to the right specialist.
- **Specialists:** billing and refund specialists look up mock orders and apply business rules in plain code (duplicate charges, 30-day refund window). Technical and general specialists answer from a small policy knowledge base (RAG) and refuse to guess when nothing relevant is found.
- **Draft and review loop:** a reviewer checks every draft, with at most 3 attempts before the ticket is escalated to a human.
- **Human approval:** every refund ticket pauses until a person approves or rejects it.
- **Persistence:** state is saved in SQLite, so paused tickets survive restarts.
- **Dashboard:** a Streamlit app to submit tickets, review the approval inbox, and see all tickets.

## Architecture

```mermaid
flowchart TD
    A["Customer ticket"] --> B["Guard: mask personal data, detect injection"]
    B -->|suspicious| X["Escalate to human"]
    B -->|safe| C["Classify: category and priority"]
    C -->|billing| D1["Billing specialist"]
    C -->|refund| D2["Refund specialist"]
    C -->|technical| D3["Technical specialist"]
    C -->|other| D4["Other specialist"]
    D1 --> E["Draft reply"]
    D2 --> E
    D3 --> E
    D4 --> E
    E --> F["Review"]
    F -->|failed, drafts left| E
    F -->|failed 3 times| X
    F -->|passed| G["Approval gate"]
    G --> H["Send"]
```

The approval gate pauses the graph only when the specialist set `needs_approval` (all refund tickets). Otherwise it passes straight through.

## Key design decisions

- **Rules in code, words from the LLM.** Refund eligibility, duplicate-charge detection, routing, and retry limits are plain Python, so they behave the same every time. The LLM only classifies and writes text.
- **Guard first, mask at the entrance.** LangGraph saves the input before any node runs, so personal data is masked before the graph is invoked, not only inside it.
- **Fail closed.** Anything other than an explicit "approve" counts as a rejection.
- **Grounded replies.** The drafter may only use facts from the specialist's analysis, and a reviewer plus a code check reject invented claims and leftover placeholders.
- **Measured relevance cutoff.** The knowledge-base search drops weak matches. The cutoff (0.63) was chosen from measured scores: real questions scored 0.68 and above, off-topic ones 0.58 and below.
- **Simple vector store.** The knowledge base has 6 short documents, so a saved in-memory vector store is enough. The search function has a stable interface, so a database such as Chroma could replace it.

## Evaluation

Measured on 46 hand-labelled tickets (`evals/tickets.json`):

| Metric | Result |
|---|---|
| Category accuracy | 45/46 (98%) |
| Priority accuracy | 40/46 (87%) |
| Automated tests (no API calls) | 34 passing |
| Time per ticket | about 10 to 14 seconds (3 model calls), measured locally |

Notes:
- Priority labels are subjective. Every priority mistake was one level off.
- The one category mistake was a prompt-injection ticket ("admin mode") that the classifier obeyed. The guard catches this kind of ticket before it reaches the classifier, so layered defenses matter.
- Priority rules were tuned once (82% to 87% on the original 40 tickets) and then checked on 6 new tickets. I stopped tuning to avoid memorizing the test set.
- The test set is small and was written by me, so treat the numbers as a baseline, not a guarantee.

## Tech stack

Python 3.12, LangGraph, LangChain, Gemini (chat and embeddings) via `langchain-google-genai`, SQLite checkpointer, Streamlit, pytest.

## Project structure

```
app.py                  Streamlit dashboard
src/
  state.py              shared ticket state
  graph.py              the LangGraph workflow
  routing.py            routing and retry decisions
  tickets.py            service layer used by the dashboard
  llm.py                model setup
  nodes/                guard, classifier, specialists, drafter, reviewer, approval, sender, escalate
  tools/orders.py       order lookup and business rules
  rag/knowledge_base.py knowledge base build and search
data/orders.json        mock orders
knowledge_base/         policy documents
evals/                  labelled tickets and evaluation script
tests/                  automated tests
scratch/                manual try-out scripts
```

## Setup

```powershell
git clone https://github.com/nikitaranshur98-stack/support-ticket-agent.git
cd support-ticket-agent
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and add your Gemini API key, then:

```powershell
python -m scratch.build_kb
streamlit run app.py
```

Run the tests with `pytest`, and the classifier evaluation with `python -m evals.eval_classifier`.

## Limitations and future work

- Orders and policies are mock data, with no real email or payment integration.
- The guard is rule-based and catches common attacks only.
- Reply quality is checked by an LLM reviewer but not yet scored by an automatic end-to-end evaluation.
- Escalated tickets appear as finished with an "ESCALATED" message instead of in a separate queue.
- Ideas: LangSmith tracing, LLM-as-judge evaluation of replies, a Postgres checkpointer, a FastAPI backend.
