# 4-Agent Software Engineering Team (LangGraph + MCP + RAG)

An autonomous, human-in-the-loop multi-agent software engineering workflow engineered with **LangGraph**, **Model Context Protocol (MCP)**, **RAG**, and **Pytest**. Given a coding task, the team retrieves coding standards, plans the implementation, writes code and unit tests, runs automated tests in a path-guarded workspace, self-heals on test failures, and pauses for human approval.

Built by **[PK Digital Agency](https://pkdigitalagency.com/)** — *Think smart. Achieve Big.*

---

## Architecture & Workflow

```text
START ──▶ Architect Agent (RAG) ──▶ Coder Agent ──▶ QA Agent (MCP + Pytest)
                                         ▲                     │
                                         │   (Test Failed)     │
                                         └─────────────────────┘
                                                               │ (Tests Passed / Max 3 Attempts)
                                                               ▼
                                                     Human Approval Gate ──▶ END
```

1. **Architect Agent (`architect_node` in `team.py`)**
   - Queries `coding_standards.md` via `rag.py` (`retrieve_rules`) to fetch relevant engineering guidelines.
   - Generates a structured 3-step implementation plan.
2. **Coder Agent (`coder_node` in `team.py`)**
   - Reads the task, architectural plan, RAG rules, and any previous QA test feedback.
   - Outputs the Python module and matching `pytest` test suite.
3. **QA & Test Agent (`qa_node` + `mcp_server.py`)**
   - Writes generated files inside a sandboxed directory guarded by `safe_path()` (blocks path traversal outside the workspace).
   - Executes `pytest -v` with timeout protection. If tests fail, routes back to the Coder Agent automatically (up to 3 attempts).
4. **Human-in-the-Loop Gate (`human_approval_node`)**
   - Uses LangGraph `interrupt()` to pause execution and present created files and `pytest` results for human review before final completion.

---

## Tech Stack

- **Orchestration & State:** LangGraph (`StateGraph`, `interrupt`)
- **Tool Protocol:** Model Context Protocol (`FastMCP` server in `mcp_server.py`)
- **Knowledge Retrieval:** Custom Markdown section chunker & retriever (`rag.py`)
- **LLM Integration:** `langchain-openai` (OpenAI-compatible client, configurable via `.env`)
- **Testing:** `pytest`
- **Observability & Visual UI:** LangSmith Tracing & LangGraph Studio (`langgraph.json`)
- **Package Management:** `uv` (`pyproject.toml`, `uv.lock`)

---

## Project Structure

```text
swe-agent-team/
├── team.py                 # LangGraph 4-agent workflow & human approval gate
├── mcp_server.py           # Custom FastMCP server (safe file I/O + pytest runner)
├── rag.py                  # Section-based RAG retriever for coding standards
├── coding_standards.md     # Engineering rules knowledge base
├── langgraph.json          # LangGraph Studio configuration
├── pyproject.toml          # Project dependencies managed with uv
└── .gitignore
```

---

## Quick Start

### 1. Clone & Install Dependencies
```bash
git clone https://github.com/pk-digital-agency/swe-agent-team.git
cd swe-agent-team
uv sync
```

### 2. Configure Environment Variables
Create a `.env` file in the project root:
```env
GROQ_API_KEY=your_api_key_here

# Optional: LangSmith Observability
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_key_here
LANGSMITH_PROJECT=pk-swe-agent-team
```

### 3. Run in Terminal
```bash
uv run python team.py
```

### 4. Run Visually in LangGraph Studio
```bash
uv run langgraph dev --allow-blocking
```

---

## About PK Digital Agency

**PK Digital Agency** engineers production-ready AI Agents, Cloud & DevOps Automation, and Performance Marketing systems.

- **Website:** [https://pkdigitalagency.com/](https://pkdigitalagency.com/)
- **Book a Discovery Call:** [Schedule via Google Meet](https://calendar.app.google/ZYN33EixnpmMAxQQ7)
- **GitHub:** [github.com/pk-digital-agency](https://github.com/pk-digital-agency)
- **Contact:** prateek.kulkarni@pkdigitalagency.com | +91 6360718913