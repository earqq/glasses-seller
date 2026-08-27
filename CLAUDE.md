# glasses-seller

WhatsApp conversational agent for a glasses retailer. Customers message the
WhatsApp number asking about specific glasses — pricing, description, images,
delivery time — and the agent answers from a MongoDB product catalog.

Stack, architecture, directory map, agent tool conventions, and the never-do /
ask-first rules are defined once, in `constitution.md` — that file is the law
of this repo. This file only covers what constitution.md doesn't: onboarding
and day-to-day commands.

## Running locally

    uv sync
    uv run fastapi dev app/main.py

## Testing

    uv run pytest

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
