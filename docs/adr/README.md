# Architecture Decision Records — glasses-seller

An ADR records **why** a decision was made, not just what the rule is. That's the gap
`constitution.md` leaves on its own: it's the enforced law (what every agent must do),
but it doesn't carry the reasoning — the alternatives that were rejected and why, the
constraint that forced the call, the condition under which it'd be worth reopening.
Per `docs/sdd-methodology.md` §10, this directory is a living document: reviewed and
diffed like code, not written once and forgotten.

## When to write one

Per the Architect subagent's definition of a real trade-off
(`.claude/agents/architect.md`): more than one reasonable approach existed, and the
choice is expensive to reverse (schema shape, an external integration's contract, the
agent's control flow) — or the decision changes or extends `constitution.md`. Not
every implementation detail needs one; if there's one obviously-correct answer given
the constitution, it doesn't need an ADR.

**Normal flow going forward**: the Architect subagent produces an options analysis and
recommendation when a real trade-off comes up; that analysis becomes the ADR's
Context/Alternatives/Decision, filed here before (or alongside) the SDD-specialist
writing the spec that implements it.

## Conventions

- One file per decision: `NNNN-kebab-case-title.md`, numbered sequentially, never
  reused even if an ADR is later superseded.
- Copy `template.md` for a new ADR.
- Status changes (accepted → superseded) are edits to the existing file, not new
  ADRs — except the ADR that supersedes it, which is its own new numbered file linking
  back.
- An ADR that codifies or amends a constitution article names that article explicitly.
  If adopting the decision requires a constitution amendment, that amendment must be
  user-approved per Article 9 before the ADR's status can move to "accepted."

## Index

| # | Title | Status | Constitution article |
|---|---|---|---|
| [0001](0001-single-react-agent.md) | Single ReAct agent, not multi-agent or a fixed pipeline | accepted | Article 2 |
| [0002](0002-repository-pattern-for-data-access.md) | Repository pattern (Protocol) for all data access | accepted | Article 2 |
| [0003](0003-direct-motor-access-mcp-dev-only.md) | Direct Motor access at runtime; MongoDB MCP is dev-tooling only | accepted | Article 3 |
| [0004](0004-anthropic-via-swappable-basechatmodel.md) | Anthropic Claude as the provider, behind a swappable `BaseChatModel` | accepted | Article 1 |
| [0005](0005-whatsapp-meta-cloud-api-direct.md) | WhatsApp via the Meta Cloud API directly, not Twilio | accepted | Article 2 |
| 0006 | Fake `ProductRepository` over mocking Motor/Mongo in tests | pending | Article 6 |

Decisions 0001–0005 were already made and already enforced by `constitution.md`
before this directory existed; each ADR records the *actual* reasoning behind the
decision, gathered directly from the project owner — not reconstructed guesswork —
which is why they're filed as `accepted` rather than a separate "backfilled" status.
0006 is still open: it needs the same treatment once the reasoning is confirmed (was
the fakes-over-mocks call informed by a past incident, or a default going in?).
