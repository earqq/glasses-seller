# C4 Level 1 — System Context (target)

The customer's world: how they arrive, what they talk to, and what that system
depends on. See [README.md](README.md) for target-vs-built status.

```mermaid
C4Context
    title System Context — glasses-seller

    Person(customer, "Customer", "Wants to buy glasses, or is browsing after seeing an ad")
    System_Ext(ads, "Facebook / TikTok Ads", "Marketing channel that drives the customer to WhatsApp")
    System_Ext(whatsapp, "WhatsApp (Meta Cloud API)", "Messaging channel between customer and agent")
    System(agent, "Glasses Seller Agent", "Answers product questions and sells glasses via a single ReAct agent")
    System_Ext(llm, "LLM Provider", "Anthropic Claude (built) — Gemini / Ollama (target, not implemented)")

    Rel(customer, ads, "Watches")
    Rel(customer, whatsapp, "Messages, after the ad")
    Rel(whatsapp, agent, "Forwards inbound messages / delivers replies")
    Rel(agent, llm, "Calls for reasoning and replies")
```

## Notes

- **Facebook/TikTok Ads** isn't a system this app integrates with via API — it's the
  discovery channel that gets a customer to open WhatsApp in the first place. Included
  here because it's part of the customer's actual journey, not because the agent talks
  to it.
- **LLM Provider**: only Anthropic Claude is built (`app/agent/llm.py`, pinned by
  `constitution.md` Article 1). Gemini/Ollama are drawn here because they appeared in
  the source sketch, but adding a second provider is an Article 8 (ask-first) decision
  and would need an Architect trade-off pass first — it's not a small addition, since
  Article 1 currently names Anthropic as *the* provider, not *a* provider.
