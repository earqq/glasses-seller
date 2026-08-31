# ADR-0001: Single ReAct agent, not multi-agent or a fixed pipeline

- Status: accepted
- Date: 2026-08-31
- Constitution article: Article 2 — Architecture

## Context

`app/agent/` implements one LangGraph ReAct-style agent — an `agent` node bound to
tools, looping with a `tools` node until the model stops requesting tools
(`app/agent/graph.py`). Article 2 makes this mandatory: "Never multi-agent, never a
fixed router→tools→respond pipeline, unless an Architect trade-off analysis explicitly
recommends it and the user approves the change."

This ADR is captured retrospectively — the decision predates this document and is
already enforced by the constitution — but the reasoning below is the project owner's
actual rationale, not a reconstruction.

## Decision

Use exactly one LangGraph ReAct-style agent (single `agent` node, one tool-calling
loop) as the entire agent runtime, for the whole conversation, regardless of what the
customer is asking about.

## Alternatives considered

- **Multi-agent** (e.g. a router dispatching to specialist sub-agents per intent —
  pricing, delivery, general Q&A) — buys clearer separation of concerns if the domain
  grows large. Costs real orchestration complexity: inter-agent handoff, shared
  conversation state, more failure modes to debug — for a project that currently has
  three tools total.
- **Fixed router→tools→respond pipeline** (deterministic intent classification, then
  dispatch) — buys predictability for a narrow, well-understood domain. Costs
  flexibility: a request that spans two intents (e.g. "what's the cheapest frame with
  delivery under 2 days") needs bespoke glue code instead of the model composing tool
  calls on its own.
- **Single ReAct agent** (chosen) — one node, one loop. Adding a capability means
  adding a tool, not adding orchestration.

## Consequences

**Accepted trade-offs:**
- No separation of concerns between conversation domains — if the product ever needs
  genuinely distinct behavior per domain (not just more tools, but different flows),
  this single loop and single system prompt would need to change shape.

**What this enables:**
- This is a simple project with no present need for multi-agent coordination — one
  loop is easier to maintain and reason about for a single-tenant service.
- New capability = new tool, following the existing `make_x_tool(repository)` factory
  pattern (Article 4). No new orchestration code required per feature.

## Revisit when

The domain expands to require genuinely distinct conversational behavior per type of
request — not just more tools hung off the same loop, but a flow that doesn't fit one
system prompt and one tool-calling loop (e.g. a fundamentally different post-sale
support flow vs. pre-sale product Q&A).
