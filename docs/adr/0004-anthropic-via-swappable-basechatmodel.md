# ADR-0004: Anthropic Claude as the provider, behind a swappable `BaseChatModel`

- Status: accepted
- Date: 2026-08-31
- Constitution article: Article 1 — Pinned stack; Article 2 — Architecture (`llm.py` boundary)

## Context

Article 1 pins Claude via `langchain-anthropic` as the LLM, "accessed only through
`app/agent/llm.py::build_llm()`." Article 2 goes further: `app/agent/llm.py` is "the
**only** module allowed to import a provider SDK," and `build_llm()` returns a
`langchain_core.language_models.BaseChatModel` — `graph.py` and everything else
depend on that type, never on a concrete provider class. The `docs/architecture/`
diagrams drawn earlier show Gemini/Ollama as target/aspirational providers, which is
what prompted this ADR.

Captured retrospectively — reasoning is the project owner's actual rationale, not a
reconstruction.

## Decision

Use Anthropic Claude as the provider today — chosen because there are Anthropic
credits available to spend — but require every call site to depend on
`BaseChatModel`, not a concrete Anthropic class, so a provider swap later is a change
to one function, not a rewrite of the agent.

## Alternatives considered

- **Pin directly to `ChatAnthropic` everywhere** — simpler today, no abstraction to
  maintain. Costs a full rewrite of every call site if the provider ever needs to
  change (credits run out, a better/cheaper model appears).
- **Build multi-provider support now** (Gemini/Ollama selectable alongside Anthropic)
  — buys optionality immediately. Costs real complexity — provider-specific quirks,
  tool-calling format differences, more testing surface — for a decision currently
  driven by "we have credits to spend right now," not a proven need for more than one
  provider.
- **Anthropic today, behind `BaseChatModel`** (chosen) — get the benefit of spending
  available credits now, without paying for multi-provider complexity before it's
  needed. The abstraction cost is genuinely small — one factory function — since
  `langchain_core` already defines the common interface.

## Consequences

**Accepted trade-offs:**
- The abstraction has exactly one real implementation today, same shape as
  [[0002-repository-pattern-for-data-access]] — it's insurance against a decision
  that's cheap to keep and expensive to unwind if skipped.

**What this enables:**
- If Anthropic credits run out or a different provider becomes preferable, only
  `app/agent/llm.py::build_llm()` changes. The graph, tools, and prompts stay
  untouched, because they only know about `BaseChatModel`.

## Revisit when

The credit/cost situation changes enough to justify actually adding a second
provider. At that point this ADR's decision doesn't change — the abstraction already
supports it — but Article 1's stack pin table needs a real multi-provider entry and a
spec for provider-selection logic, which doesn't exist yet.
