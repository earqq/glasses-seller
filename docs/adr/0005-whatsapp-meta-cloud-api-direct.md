# ADR-0005: WhatsApp via the Meta Cloud API directly, not Twilio

- Status: accepted
- Date: 2026-08-31
- Constitution article: Article 1 — Pinned stack (channel)

## Context

Article 1 pins the channel as "WhatsApp via the Meta Cloud API directly (not
Twilio)." Article 2 names `app/channels/whatsapp/` as the intended location for the
Meta Graph API client, webhook signature verification, and inbound payload schemas —
none of which exist under `app/` yet (per `docs/architecture/README.md`'s
implementation-status table).

Captured retrospectively — reasoning is the project owner's actual rationale, not a
reconstruction.

## Decision

Integrate with WhatsApp through Meta's own Cloud API directly, not through Twilio's
WhatsApp Business API wrapper.

## Alternatives considered

- **Twilio** — buys a more polished SDK and dashboard, and Twilio's abstraction over
  WhatsApp's API surface. Costs Twilio's per-message markup on top of Meta's own
  conversation-based pricing, plus an extra vendor layer between the app and Meta
  (less direct control over webhook payloads and template configuration).
- **Meta Cloud API directly** (chosen) — cheaper (no Twilio markup) and more
  configurable (no intermediary hiding webhook/template details). Costs more
  integration work owned by this project — signature verification and payload parsing
  are on us, not a vendor SDK — which is exactly why Article 2 calls out
  `app/channels/whatsapp/` as real work, not a thin SDK call.

## Consequences

**Accepted trade-offs:**
- More integration surface owned in-house (webhook signature verification, payload
  schemas) instead of a vendor SDK handling it. This cost is still ahead, not yet
  paid — the directory doesn't exist under `app/` yet.

**What this enables:**
- No per-message vendor markup on top of Meta's own pricing.
- Direct access to WhatsApp's actual API surface (templates, interactive messages,
  etc.) without waiting on Twilio's wrapper to catch up to a feature.

## Revisit when

Owning webhook/signature/payload handling in-house turns out to cost more in
maintenance than the markup it avoids — e.g. if Meta's API changes often enough that
absorbing that churn directly becomes a real burden relative to letting a vendor
absorb it instead.
