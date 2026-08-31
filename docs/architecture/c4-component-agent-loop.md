# C4 Level 3 — Component: the agent's internal request loop (target)

Inside the "Agent Backend" container: what happens between an inbound query and the
`200` response. Drawn as a flowchart rather than Mermaid's `C4Component` block syntax,
because the source diagram is a control-flow loop (with branching and a cycle back to
the model), which `C4Component`'s box-and-boundary syntax can't express — a flowchart
captures the actual shape more faithfully. See [README.md](README.md) for
target-vs-built status.

```mermaid
flowchart TD
    subgraph reactAgent["React agent"]
        query["User query"] --> memory["Get session memory"]
        memory --> model["Use model for answer"]
        model --> thought["Thought"]
        thought --> finished{"Finished?"}
        finished -- no --> action["Action (tools)"]
        action --> model
        finished -- yes --> validate["validate"]
        validate --> faithfulness["faithfulness"]
        validate --> completeness["Completeness"]
        faithfulness --> passed{"validation passed?"}
        completeness --> passed
        passed -- yes --> response["response 200"]
        passed -- no --> model
    end
```

## Notes — what this maps to in `app/agent/graph.py` today

- **User query → Get session memory → Use model for answer**: roughly matches the
  real graph's `START → agent` edge. "Get session memory" isn't a separate node in
  code — it's implicit in how the LangGraph checkpointer loads prior messages for a
  given `thread_id` before the `agent` node runs.
- **Thought → Finished? → Action (tools) → (loop back)**: this **is** built, as the
  `agent ⇄ tools` loop — `tools_condition` decides whether the model's last response
  contains a tool call (`Action`) or not (`Finished`), matching
  `graph.add_conditional_edges("agent", tools_condition)` /
  `graph.add_edge("tools", "agent")`.
- **validate / faithfulness / Completeness / validation passed**: **not built**. The
  real graph terminates immediately once `tools_condition` finds no tool call — there
  is no post-answer validation node, and no retry-on-failed-validation loop back to
  the model. If this gets built, it's a new node (or subgraph) inserted between the
  current terminal edge and the graph's exit, and needs its own spec: what makes an
  answer "faithful" or "complete" has to be defined in EARS terms (measurable, per the
  spec gate) before a Builder can implement it — "faithfulness" as drawn here isn't
  falsifiable yet.
