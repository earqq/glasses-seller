# ADR-0002: Repository pattern (Protocol) for all data access

- Status: accepted
- Date: 2026-08-31
- Constitution article: Article 2 — Architecture (repository pattern mandatory); Article 3 — Data access boundary

## Context

`app/catalog/repository.py` defines `ProductRepository` as a `typing.Protocol`;
`app/catalog/mongo_repository.py`'s `MongoProductRepository` is the only concrete
implementation, backed by Motor. Article 2 makes this mandatory for any new data
access: "define the interface as a `Protocol` before writing the concrete
implementation." Agent tools depend on the Protocol, never on Motor or MongoDB
specifics directly.

Captured retrospectively — reasoning is the project owner's actual rationale, not a
reconstruction.

## Decision

All data access goes through a `Protocol`-defined repository interface. Callers
(agent tools, services) depend only on that interface; the concrete implementation is
a swappable detail behind it.

## Alternatives considered

- **Call Motor directly from tools/services** — costs nothing upfront, no indirection
  to maintain. Costs everything later: every caller is coupled to MongoDB's driver and
  document shape, so a database migration means touching every call site instead of
  one implementation.
- **An ODM** (Beanie, ODMantic) — buys some of the same swappability plus built-in
  schema validation. Costs a new dependency and its own migration risk; Pydantic
  already covers validation (`Product` schema, Article 3) without one.
- **Repository via Protocol** (chosen) — the interface is the seam. We kind of need,
  after this, to change to another database — a repository swap means a new class
  implementing the same Protocol, not a rewrite of every consumer.

## Consequences

**Accepted trade-offs:**
- Extra indirection for a project with exactly one implementation today — the
  Protocol has a single conformer (`MongoProductRepository`), so this abstraction is
  "insurance" paid before the second implementation exists.
- Structural conformance (duck typing via `Protocol`) means nothing enforces at
  compile time that a new implementation actually satisfies the contract — only tests
  do.

**What this enables:**
- A future database swap is a new class implementing `ProductRepository`, not a
  rewrite of every tool that touches the catalog.
- Tests can use an in-memory `FakeProductRepository` without touching Mongo at all —
  this is also the mechanism [[0006-fakes-over-mocks-for-repository-tests]] depends on.

## Revisit when

A second concrete implementation is actually needed — a real database migration is
underway. At that point, confirm the Protocol's current shape (designed against
Mongo's access patterns) still fits the new backend's constraints; it may need
adjustment, not just a new implementation.
