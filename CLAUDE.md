# glasses-seller

WhatsApp conversational agent for a glasses retailer. Customers message the
WhatsApp number asking about specific glasses — pricing, description, images,
delivery time — and the agent answers from a MongoDB product catalog.

## Stack

- **API**: FastAPI
- **Agent**: LangGraph — a single ReAct-style agent (not multi-agent, not a
  fixed pipeline). One `agent` node bound to tools, looping with a `tools`
  node until the model stops requesting tools.
- **LLM**: Claude, via `langchain-anthropic`
- **Data**: MongoDB, accessed at runtime via Motor (async driver) — **not**
  MCP. A MongoDB MCP server may be connected in Claude Code sessions for this
  project, but that's for development-time use only (schema inspection,
  seeding, debugging). The running app never talks to Mongo through MCP.
- **Conversation memory**: LangGraph checkpointer, `thread_id` = sender's
  WhatsApp phone number, backed by `langgraph-checkpoint-mongodb`.
- **Channel**: WhatsApp via the Meta Cloud API directly (not Twilio).
- **Package manager**: `uv` — see `pyproject.toml`.

## Directory map

- `app/agent/` — the LangGraph graph, its tools, and prompts
- `app/catalog/` — `ProductRepository` interface + Mongo implementation
- `app/channels/whatsapp/` — Meta Graph API client, webhook signature
  verification, inbound payload schemas
- `app/api/routes/` — `whatsapp.py` (webhook), `chat.py` (plain HTTP test
  endpoint that exercises the agent without WhatsApp)
- `app/services/conversation_service.py` — glues webhook → agent → reply
- `scripts/seed_products.py` — seeds sample catalog data for local dev

## Running locally

    uv sync
    uv run fastapi dev app/main.py

## Testing

    uv run pytest

## Conventions

- Tools in `app/agent/tools/` stay small and non-overlapping — one tool, one
  clear job (semantic search vs. exact lookup vs. delivery estimate).
- The agent's system prompt (`app/agent/prompts.py`) is scoped hard to the
  glasses catalog domain — it should decline off-topic requests rather than
  improvise.

## Development process (SDD)

This project follows Spec-Driven Development. The **Orchestrator** subagent
(`.claude/agents/orchestrator.md`) is the default identity for any non-trivial
task — it decomposes intent and routes to **Architect** (trade-off analysis),
**SDD-specialist** (writes `spec.md`/`plan.md`/`tasks.md`), and **Builder**
(implements against approved tasks). Rules are enforced, not suggested:

- `constitution.md` — the law of the repo (stack, architecture, never-do
  list, ask-first gate). All agents read it every session.
- `docs/sdd-methodology.md` — the method itself (gates, EARS syntax, atomic
  decomposition, drift rule).
- `specs/<feature-slug>/` — per-feature `spec.md`/`plan.md`/`tasks.md`,
  built from the templates in `docs/sdd-templates/`.

Spec is the source of truth; code is a derived artifact. If code and spec
disagree, the code is wrong.
