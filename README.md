# agentic-ai-lab

A beginner-friendly, step-by-step lab for learning how to build **Agentic AI Systems**—from a minimal execution loop to MCP tools, A2A multi-agent collaboration, distributed reliability, evaluation, and safety.

## Learning Path

1. **`01_minimal_harness/`** — Build an execution loop (`Sample -> Parse -> Dispatch -> Observe`), add a bounded `read_file` tool, and enforce `Budget` limits.
2. **`02_memory_and_context/`** — Add short-term message trimming and externalized `progress.md` notes.
3. **`03_mcp_tool_server/`** — Move tools into a standalone `stdio` MCP server with input validation.
4. **`04_a2a_multi_agent/`** — Expose Agent Cards and collaborate across agents using A2A.
5. **`05_eval_and_safety/`** — Track success rate, token costs (`CostTracker`), and Human-in-the-Loop (HITL) approvals.
6. **`06_distributed_reliability/`** — Protect distributed agents with `SimpleCircuitBreaker` and `IdempotencyStore`.

## Book Chapter Mapping

| Book Chapters | Topic | Lab Module |
| :--- | :--- | :--- |
| Ch 1 & Ch 3 | Foundations, Harnesses & Execution Loops | `01_minimal_harness/` |
| Ch 2 | Cognitive Architecture, Memory & Context | `02_memory_and_context/` |
| Ch 4 | Interoperability Imperative *(conceptual)* | — |
| Ch 5 & Ch 6 | MCP Architecture, Security & Deployment | `03_mcp_tool_server/` |
| Ch 7 & Ch 8 | A2A Fundamentals & Multi-Agent Systems | `04_a2a_multi_agent/` |
| Ch 9 | Distributed Deployment & Reliability | `06_distributed_reliability/` |
| Ch 10 | Evaluation Frameworks & Benchmarking | `05_eval_and_safety/` |
| Ch 11, 12, 13 | Governance, SLMs & Future *(conceptual)* | — |

## Quick Start

```bash
# 1. Copy environment template and add your API key
cp .env.example .env

# 2. Install dependencies (using uv or pip)
uv sync
# or: pip install -e .

# 3. Run tests
pytest -q
```
