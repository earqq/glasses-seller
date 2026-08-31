# Sequence — a customer's purchase journey (target)

One customer, three turns: product Q&A, then pricing/delivery Q&A, then payment and
shipping. See [README.md](README.md) for target-vs-built status — the third turn in
particular describes capability that doesn't exist yet.

```mermaid
sequenceDiagram
    actor Customer
    participant WhatsApp
    participant Agent as Agent (backend)

    Customer->>WhatsApp: Ask for glasses information
    WhatsApp->>Agent: Send message to agent api
    activate Agent
    Note right of Agent: ReAct loop answers (may call search_products / get_product_details)
    Agent-->>WhatsApp: return response
    deactivate Agent
    WhatsApp-->>Customer: return response

    Customer->>WhatsApp: Ask for costs, payments, delivery
    WhatsApp->>Agent: Send message to agent api
    activate Agent
    Note right of Agent: ReAct loop answers (may call get_delivery_estimate)
    Agent-->>WhatsApp: return response
    deactivate Agent
    WhatsApp-->>Customer: return response

    Customer->>WhatsApp: Make payment and schedule item pickup
    WhatsApp->>Agent: Send message to agent api
    activate Agent
    Note right of Agent: target — registers sale + shipping (not implemented)
    deactivate Agent
```

## Notes

- Turns 1 and 2 map to real, built tools: `search_products` / `get_product_details`
  for the first, `get_delivery_estimate` for the second — see
  `app/agent/tools/`.
- Turn 3 ("make payment and schedule item picking") has **no backing implementation**.
  There is no payment tool, no order/sale record, and no shipping-scheduling tool
  under `app/agent/tools/`, and no `Product`-adjacent schema for an order exists in
  `app/catalog/schemas.py`. This is the largest gap between this sequence diagram and
  the built system — it implies new data entities (an order/sale record), a payment
  integration (external, so Article 8 ask-first), and at least one new tool, which is
  feature-sized work, not a small addition.
- The transport itself (`WhatsApp → Send message to agent api`) is also target: the
  webhook route this implies (`app/api/routes/whatsapp.py` per `constitution.md`
  Article 2) doesn't exist yet. Today the only real entry point is
  `app/api/routes/chat.py`, a plain HTTP test harness with no WhatsApp involved.
