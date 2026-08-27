# Harness Engineering — Reference

> Portable notes on what a "harness" is and how to build one. Not project-specific —
> copy this file as a starting point for any new project.

---

## 1. What a harness is

The model (Claude, GPT, Gemini, whatever) is the engine — powerful, but unpredictable
on its own: it can hallucinate, drift off-task, forget, or confidently report success
on work that's actually broken. The **harness** is everything you build *around* the
model to make it reliable: what it sees, what it can do, what persists, and what
checks its work.

**Why this matters more than which model you pick**: models change every few months.
If your logic lives in prompting tricks tuned to one specific model, every new release
breaks it and you start over. If your logic lives in the harness — files in your repo,
rules you wrote, checks you enforce — the model becomes a swappable part. Today
Claude, tomorrow something else; the harness doesn't change, only the "brain" plugged
into it.

---

## 2. The four pillars

| Pillar | Question it answers | Failure mode if missing |
|---|---|---|
| **Context** | What does the model see this turn? | Bloated prompts degrade output quality; missing context causes hallucination |
| **Tools** | What can it actually do? | Too many/overlapping tools confuse the model; too few block real work |
| **Memory** | What persists across turns/sessions? | Re-deriving everything every session wastes tokens and loses continuity |
| **Verification** | How do you know it actually worked? | The model's own "done!" is not evidence — untrusted claims become silent bugs |

### Context
- Keep the always-loaded entry file (`AGENTS.md` / `CLAUDE.md`) short — it's loaded
  every session, so its size is a permanent tax on every turn.
- Put authoritative rules in **one place**; have the entry file *reference* them, never
  duplicate them. Duplication drifts — one copy gets updated, the other doesn't.
- Less is more: a lean, well-scoped prompt beats an exhaustive one. More rules ≠
  better compliance; past a point, it degrades it.

### Tools
- One tool, one clear job. Prefer a few general-purpose tools over many
  hyper-specialized ones (a real case: dropping 16 specialized tools down to just
  Bash + filesystem access made an agent 3x faster, cheaper, and more accurate on the
  same benchmark).
- Restrict tool access **per role**, don't default to "all tools" for every agent
  identity. If a role's job description says "never writes code," its actual tool
  list should make that physically true (no `Edit`/`Write`), not just state it as a
  convention.
- MCP servers are how you add real new capability (e.g., DB inspection). Add them
  deliberately — each one is surface area a model can misuse or get distracted by.
  Prefer read-only scoping for dev-tooling MCPs unless a write capability is actually
  needed and nothing else already covers it.

### Memory
- Persist progress as **files in the repo** (a task list with checkboxes, a
  progress/decision log), not as chat history. A new session should be able to read
  those files and resume, instead of needing the full conversation replayed into
  context.
- This is what makes long-running or multi-session work tractable without the context
  window filling up and quality degrading.

### Verification
- An agent's claim that it finished is just more generated text — treat it as
  unverified until something mechanical checks it (a test, a lint pass, a command
  with expected output, a diff against a spec).
- Define the check *before* the work starts (a task's "definition of done"), not
  after — retrofitting verification tends to just rationalize whatever got built.
- The harness — not the agent — should be the thing that decides "done." If nothing
  enforces the check, it's a hope, not a gate.

---

## 3. Three practical rules for building one

1. **The harness lives in your repo, as files.** Not chat memory, not an external
   app — an entry-point file, an optional pre-flight/verification script, a
   task-tracking file, a progress log. Ordinary version-controlled files that
   reference each other.
2. **Don't use one agent for everything.** Split by role when a task is genuinely big
   enough to benefit (a lead that decomposes/routes, an implementer, a reviewer) — but
   don't manufacture roles for trivial work; that's over-engineering in the other
   direction.
3. **Verify — don't trust.** Every "done" needs a mechanical check behind it. This is
   usually the pillar that's weakest in practice: rules about testing get written down
   long before they get enforced.

---

## 4. A subtlety worth naming explicitly: two harnesses, not one

If you're using an AI coding tool (Claude Code, etc.) to *build* an agent-based
product, you have **two separate harnesses in the same repo**, and they don't share
pillars:

- **The coding-time harness** — how you build the software. Its context is your
  `CLAUDE.md`/constitution files; its tools are your dev subagents and MCP servers;
  its memory is your spec/plan/task files; its verification is your test suite and
  gates. This harness never ships — it's scaffolding for development.
- **The runtime harness** — the actual product's agent. Its context is its system
  prompt and conversation state; its tools are what it calls in production; its
  memory is its own persistence layer (e.g. a checkpointer); its verification is
  whatever grounds its answers in real data instead of letting it improvise.

Don't reuse a coding-time pattern in the runtime harness (or vice versa) just because
it worked well on one side — a multi-agent review pipeline makes sense for building
code; it's usually the wrong shape for a single customer-facing chat agent answering
"what's the price of these glasses."

---

## 5. Starting checklist for a new project

- [ ] Write a short entry-point file (`CLAUDE.md`/`AGENTS.md`), under ~150-200 lines
- [ ] Put enforceable rules in one authoritative file; have the entry file link to it,
      not restate it
- [ ] If you split work across agent roles, give each an explicit tool allowlist that
      matches its job description — don't default to "all tools"
- [ ] Add MCP servers only for real, deliberate capability gaps; scope read-only by
      default
- [ ] Persist task/progress state as files a fresh session can read to resume
- [ ] Define the verification check for "done" before starting the work, and make it
      mechanical (test, lint, command output) — never "looks right"
- [ ] Isolate the one place a swappable dependency (LLM provider, a specific vendor
      API) gets instantiated, so replacing it later touches one file, not every
      call site
