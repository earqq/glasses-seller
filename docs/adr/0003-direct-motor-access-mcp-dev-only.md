# ADR-0003: Direct Motor access at runtime; MongoDB MCP is dev-tooling only

- Status: accepted
- Date: 2026-08-31
- Constitution article: Article 3 — Data access boundary

## Context

`.mcp.json` declares a MongoDB MCP server (read-only by default) for development-time
use — schema inspection, seeding, debugging. Article 3 states runtime database access
is always direct via Motor, never MCP, and Article 7 makes talking to MongoDB via MCP
from application runtime code a never-do.

Captured retrospectively — reasoning is the project owner's actual rationale, not a
reconstruction.

## Decision

The running application — webhook handlers, agent tools, repository implementations —
talks to MongoDB exclusively through Motor, the async driver. MCP is a development-
time tool only, for a human or coding agent inspecting/seeding data during a session.

## Alternatives considered

- **Route runtime queries through MCP too** (one connection path for both dev
  inspection and the live app) — buys one fewer thing to configure. Costs putting a
  tool built for interactive, coding-assistant use into the hot path of a live
  customer request — MCP is for coding, Motor is for live agent working. They're built
  for different jobs: an MCP server's connection lifecycle and latency profile are
  tuned for an agent poking at data during development, not for serving a WhatsApp
  reply under real request pressure.
- **Direct Motor at runtime, MCP dev-only** (chosen) — each tool stays scoped to the
  job it's actually good at.

## Consequences

**Accepted trade-offs:**
- Two different ways of talking to MongoDB exist in the project (Motor for the app,
  MCP for dev) — a contributor has to know which applies where. The constitution
  states this explicitly (Article 3, Article 7), so it's not a silent trap, but it is
  a thing to learn.

**What this enables:**
- The production request path depends only on a driver built for that purpose, with no
  coding-assistant integration anywhere near it.
- MCP can stay read-only by default (safe for a coding agent to use freely) without
  that restriction limiting the running app in any way — the two are fully decoupled.

## Revisit when

This isn't really a trade-off likely to be reopened by project growth — it's a
category distinction (build-time tool vs. runtime dependency), not a scale-driven
choice. It would only be revisited if MCP servers themselves became something
purpose-built for production request-serving, which is not what they're for today.
