# Constitution — glasses-seller

> This is the law of the repository. The Orchestrator, Architect, SDD-specialist, and
> Builder subagents read this at the start of every session. No subagent may violate it
> without explicit human escalation, and no subagent may edit this file directly.

---

## Article 1 — Pinned stack

| Component | Version / Tool |
|---|---|
| Python | `>=3.12` |
| Package manager | `uv` — no `pip install`, no bare `venv` |
| API framework | FastAPI |
| Agent orchestration | LangGraph |
| LLM | Claude, via `langchain-anthropic` — default provider, accessed only through `app/agent/llm.py::build_llm()` |
| Database | MongoDB, accessed at runtime via Motor (async) |
| Conversation memory | LangGraph checkpointer (`langgraph-checkpoint-mongodb`) |
| Channel | WhatsApp via the Meta Cloud API directly (not Twilio) |
| Tests | `pytest` / `pytest-asyncio` |
| Lint | `ruff` |

No new dependency (`uv add ...`) without going through the ask-first gate (Article 8).

---

## Article 2 — Architecture

- `app/agent/` — the LangGraph graph, its tools, and prompts. **Single ReAct-style
  agent** (an `agent` node bound to tools, looping with a `tools` node until the model
  stops requesting tools). Never multi-agent, never a fixed router→tools→respond
  pipeline, unless an Architect trade-off analysis explicitly recommends it and the
  user approves the change.
- `app/catalog/` — `ProductRepository` (a `typing.Protocol`) + `MongoProductRepository`
  (the Motor-backed implementation). Agent tools depend on the Protocol, never on Motor
  or MongoDB specifics directly.
- `app/agent/llm.py` — the **only** module allowed to import a provider SDK
  (`langchain_anthropic` or any future equivalent). `build_llm()` returns a
  `langchain_core.language_models.BaseChatModel`; `graph.py` and everything else depend
  on that type, never on a concrete provider class. This is what keeps the model
  swappable without touching the graph or tools — the harness stays, the model doesn't
  have to.
- `app/channels/whatsapp/` — Meta Graph API client, webhook signature verification,
  inbound payload schemas.
- `app/api/routes/` — `whatsapp.py` (webhook), `chat.py` (plain HTTP test harness that
  exercises the agent without WhatsApp).
- `app/services/` — glue between an inbound webhook, the agent, and the WhatsApp reply.
- `app/core/` — settings via `pydantic-settings`, validated (fails fast) at import time.

**Repository pattern is mandatory** for any new data access: define the interface as a
`Protocol` before writing the concrete implementation — same shape as
`ProductRepository` / `MongoProductRepository`.

**Simplicity gate**: if new functionality fits into an existing module by extending
what's there, do not create a new module. A new top-level module must be justified
explicitly in its spec.

---

## Article 3 — Data access boundary

- Runtime database access is **always** direct via Motor — never MCP. A MongoDB MCP
  server is declared in `.mcp.json` (committed, read-only by default) for
  development-time use only (schema inspection, seeding, debugging). The running app
  never talks to Mongo through MCP.
- Product `_id`s are Mongo `ObjectId`s. Repository implementations convert to/from
  plain `str` at the boundary — nothing above the repository layer (tools, or any
  schema surfaced to the agent) should ever see a raw `ObjectId`.

---

## Article 4 — Agent tools

- Tools in `app/agent/tools/` stay small and non-overlapping — one tool, one clear
  job (semantic search vs. exact lookup vs. delivery estimate).
- Each tool is a factory function (`make_x_tool(repository)`) that closes over a
  `ProductRepository` and returns a `@tool`-decorated function — this is how a tool
  gets its dependency without a global variable.
- Tool return values are LLM-readable `str`, never raw Pydantic or database objects.
- A tool's docstring **is** its description to the model. Be precise about *when* to
  use it versus the other tools — that precision is what keeps tools non-overlapping.

---

## Article 5 — Agent scope

- The system prompt (`app/agent/prompts.py`) is scoped hard to the glasses catalog
  domain. It must decline off-topic requests rather than improvise.
- The agent must never invent product details, prices, or delivery times — it may
  only state what a tool call actually returned.

---

## Article 6 — Testing

- `scripts/verify.sh` (ruff + pytest) must pass before any task is marked done. This
  is the single canonical verification command — do not substitute an ad hoc subset
  of it.
- Prefer a fake `ProductRepository` (in-memory, structurally satisfies the `Protocol`)
  over mocking Motor/Mongo directly for agent/graph tests. Mocking the database layer
  risks hiding real query bugs behind a mock that always "succeeds."
- Every new behavioral rule introduced by a spec gets at least one test; every
  `shall not` rule gets a negative test.

---

## Article 7 — Never-do list

- Never commit `.env`, API keys, or the WhatsApp app secret.
- Never talk to MongoDB via MCP from application runtime code — MCP is dev-tooling
  only, per Article 3.
- Never skip git hooks (`--no-verify`) or bypass signing to force a commit through.
- Never delete or weaken a test to make it pass.
- Never force-push, `git reset --hard`, or run another destructive git operation
  without explicit user confirmation for that specific action.
- Never add a new external dependency, MCP server, or Claude Code skill without going
  through Article 8.

---

## Article 8 — Ask-first gate

Requires explicit user approval before proceeding:

- A new dependency (`uv add ...`)
- A change to the `Product` schema or any MongoDB document shape already in use
- A new external integration (real WhatsApp send/receive going live, a new
  third-party API)
- Any deployment or infrastructure decision (cloud provider, hosting service, CI/CD)
- Any change to this file

---

## Article 9 — Amendments

`constitution.md` changes only via an explicit, user-approved edit. The SDD-specialist
may *propose* an amendment as part of a spec — when a feature reveals that the
constitution needs updating — but must never edit this file directly. The proposed
change is presented to the user for approval first.
