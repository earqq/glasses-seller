# C4 Level 2 — Container (target)

The deployable pieces inside "Glasses Seller Agent" from the context diagram, and
what each one talks to. See [README.md](README.md) for target-vs-built status.

```mermaid
C4Container
    title Container diagram — glasses-seller

    Person(customer, "Customer")
    System_Ext(whatsapp, "WhatsApp", "Meta Cloud API")
    System_Ext(llm, "LLM API", "Anthropic (built); Gemini/Ollama (target)")

    Container_Boundary(backend, "glasses-seller backend") {
        Container(agentBackend, "Agent Backend", "FastAPI + LangGraph", "Runs the ReAct agent loop; exposes /chat and the WhatsApp webhook")
        ContainerDb(mongo, "MongoDB", "Motor (async)", "Product catalog + LangGraph checkpointer (conversation memory)")
        ContainerDb(redis, "Redis", "target, not implemented", "Proposed short-lived session/state store")
    }

    Rel(customer, whatsapp, "Sends / receives messages")
    Rel(whatsapp, agentBackend, "Webhook (target — not yet built)")
    Rel(agentBackend, mongo, "Reads catalog, persists conversation state")
    Rel(agentBackend, redis, "(target) short-lived session state")
    Rel(agentBackend, llm, "Chat completion calls")
```

## Notes

- **Agent Backend** is the one container that's substantially real today:
  `app/agent/graph.py` (the LangGraph graph), `app/catalog/` (repository), and
  `app/api/routes/chat.py` (currently a plain HTTP test harness, not the WhatsApp
  webhook itself).
- **MongoDB** does double duty already: `MongoProductRepository` for the catalog, and
  `langgraph-checkpoint-mongodb` for conversation memory (thread-per-sender). No
  second datastore exists in `pyproject.toml`.
- **Redis** has no justification in the codebase yet — there's no session data today
  that MongoDB's checkpointer doesn't already cover. If this gets proposed for real,
  it needs an Architect trade-off pass (what does Redis buy over the existing
  checkpointer?) before an SDD-specialist writes a spec for it — per Article 8, a new
  datastore is an ask-first decision.
- **WhatsApp webhook**: `constitution.md` Article 2 names `app/channels/whatsapp/` and
  `app/api/routes/whatsapp.py` as the intended location, but neither exists under
  `app/` yet.
