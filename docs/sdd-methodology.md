# SDD Methodology — Quick Reference

> Distilled from a 24-lesson Spec-Driven Development course. This is the **canonical
> methodological reference** for all agents (Orchestrator, Architect, SDD-specialist,
> Builder). When in doubt about HOW the method works, consult this file.
>
> Project-specific rules (stack, conventions, never-do list, etc.) live in
> `constitution.md`. This document is method-only.

---

## 1. The core principle

**Spec is the source of truth. Code is a derived artifact.**

If code and spec disagree → **the code is wrong**, not the spec. You fix the code, or
you formally amend the spec. Never silently rewrite the spec to match the code.

This inverts the legacy mental model where code is reality and docs drift. In SDD,
the spec is the system of record; the code is what the spec compiles to.

---

## 2. The pipeline

```
Intent (vague user request)
   ↓  ┌─ Architect (only if real architectural trade-offs exist) ─┐
   ↓  │
   ↓  ↓
spec.md (what + why)
   ↓ ↑ [SPEC GATE]
plan.md (how)
   ↓ ↑ [PLAN GATE]   ← may surface findings that retroact the spec
tasks.md (atomic steps)
   ↓ ↑ [TASKS GATE]
implementation
   ↓ ↑ [IMPLEMENTATION GATE]
DONE
```

Each `[GATE]` is a deterministic stop. The system cannot proceed to the next phase
until the current one passes its checklist.

### Agent responsibilities

| Agent | Phase | Output |
|---|---|---|
| **Orchestrator** | All — decompose, route, reconcile | Routing decisions, validation of subagent output |
| **Architect** | Pre-spec (only if real trade-offs) | Trade-off analysis, recommendation, ADR |
| **SDD-specialist** | spec / plan / tasks | Formal SDD artifacts |
| **Builder** | implementation | Code, tests, verification evidence |

---

## 3. Gates

### Clarification gate (during spec drafting)

**Rule**: if a requirement cannot be expressed in EARS without inventing details,
mark it `[NEEDS CLARIFICATION]` and **block** progress.

- Hard stop when `[NEEDS CLARIFICATION]` items touch **auth, PII, money, permissions,
  or deletion** — even one is enough.
- Soft stop when more than 5 items accumulate.
- Unclear text is a **defect**, not an inconvenience.

### Spec gate (closing spec.md)

- [ ] Zero unresolved `[NEEDS CLARIFICATION]`
- [ ] Every success criterion is **falsifiable** (measurable, not subjective)
- [ ] Explicit `do-not list` (negatives matter as much as positives)
- [ ] Every behavioral rule in EARS format
- [ ] Relevant constitution articles acknowledged or marked N/A

### Plan gate (closing plan.md)

- [ ] Architecture rationale documented
- [ ] Plan-level findings (F-*) resolved (may force spec amendment)
- [ ] Risks mapped with **detection + rollback** per risk
- [ ] Variants considered for non-obvious decisions
- [ ] Quickstart ≤ 6 steps (proof of simplicity)
- [ ] Files affected listed concretely
- [ ] Constitution compliance verified

### Tasks gate (closing tasks.md)

- [ ] Each task is **1-3 files maximum**
- [ ] Each task is **reviewable in <5 minutes**
- [ ] Each task has a **machine-checkable** verification step
- [ ] Tasks ordered by phase (A scaffolding → B data → C contracts → D logic →
      E UI → F polish)
- [ ] `[P]` tags only where shared-file collisions are impossible
- [ ] Tasks derive from contracts (spec / plan), not free-form brainstorm

### Implementation gate (closing each task)

- [ ] Diff matches the task's allowed-files list (no drift)
- [ ] Verification command produced expected output (evidence)
- [ ] Tests passing (unit + feature where applicable)
- [ ] Constitution rules respected (never-do list, ask-first list)
- [ ] If drift was needed but not applied: reported to the Orchestrator for a new task

---

## 4. EARS syntax (5 templates)

EARS = Easy Approach to Requirements Syntax. Every behavioral rule must fit one of
these templates:

| Template | Use case | Example |
|---|---|---|
| **Ubiquitous**: `The system shall {invariant}` | Always-true rules | The system shall never invent a price the catalog didn't return. |
| **Event-driven** (`when`): `When {trigger}, the system shall {response}` | Discrete events, **happy path** | When a customer asks about a product by name, the system shall call search_products before answering. |
| **State-driven** (`while`): `While {state}, the system shall {behavior}` | Behavior during a state | While no product has been identified yet, the system shall ask a clarifying question instead of guessing. |
| **Optional** (`where`): `Where {feature is enabled}, the system shall {behavior}` | Feature-flag-gated behavior | Where vector search is enabled, the system shall rank results by semantic similarity. |
| **Unwanted** (`if`): `If {error/invalid}, then the system shall {response}` | **Error / abuse paths** | If a product id does not resolve, then the system shall report "no product found" instead of failing silently. |

### Golden rule

- `when` = happy path, single trigger
- `while` = persistent state with start/end
- `if` = error or abuse path

**Never use `when` for errors. Never use `if` for normal flow.** Mixing them produces
buggy error handling because agents map them to different code structures (event
listeners vs try/catch vs boolean flags).

---

## 5. Atomic decomposition (Phase 3 of pipeline)

The decomposition philosophy is **forced**, not optional:

> If a task is too big to review in under 5 minutes, it is too big for an agent to
> execute reliably.

### Rules

- **One task = one PR = one verification step**
- **1-3 files** per task maximum (3 only if tightly coupled)
- **Verification must be machine-checkable**: a test, a CLI command with expected
  output, a `grep`, a `diff`. Never "looks good to me".
- **Tasks derive from contracts**, not brainstorm:
  - Each data entity → schema + validation + repository method
  - Each tool → factory function + docstring + test
  - Each acceptance criterion → at least one test
  - Each `system shall not` → negative test or guardrail
- **No "while I'm here" refactors**. If a task touches a file outside its scope,
  that's drift (see §6).

### Phase ordering (dependency-driven)

| Phase | Purpose |
|---|---|
| **A** Scaffolding | Config, empty modules, no data deps |
| **B** Data model | Pydantic schemas, repository interfaces |
| **C** Contracts | Repository implementations, tool signatures |
| **D** Core logic | Tools, graph wiring, services |
| **E** Wiring | Route handlers, app assembly |
| **F** Polish | Tests, observability, external blockers |

### Parallelization rule

A task may be tagged `[P]` (parallel-safe) ONLY if it shares no files with other
parallel tasks AND its interface is fully defined upstream. Otherwise: sequential
within phase.

---

## 6. Drift rule (zero tolerance)

> Drift = any change to a file not listed in the active task's scope.

If you discover during implementation that you NEED to touch a file outside scope:

1. **STOP**. Do not just edit it.
2. Report drift to the Orchestrator: "task T-X requires changes to file Y, which is
   out of scope."
3. Resolve via one of:
   - Update spec/plan/tasks formally (return to SDD-specialist), then continue
   - Create a separate new task for the out-of-scope change, execute it as its own PR
4. **Never** smuggle the change into the current PR. That breaks traceability and
   creates the patchwork entropy SDD is designed to prevent.

The only honest response to "I need to also change X" is to make X visible.

---

## 7. Spec-first for bugs

Bug fixes follow the same pipeline as features. **Do not patch code without updating
the spec.**

### Bug workflow

1. **Diagnose** — read logs, reproduce, identify root cause (Orchestrator, not
   Builder)
2. **Check spec coverage**:
   - **Spec covers the case** → the code is broken; Builder writes regression test +
     fix
   - **Spec does not cover the case** → spec is incomplete; SDD-specialist updates
     spec with the new rule, then Builder writes regression test + fix
3. **Test first** (TDD for security-critical bugs): write the failing test (red),
   then the fix (green)
4. **Audit trail**: every bug fix leaves a test that proves the regression won't
   return

The reason: if you patch code without updating the spec, the next agent or developer
reads the old spec, misunderstands the rule, and reintroduces the bug. Patchwork
entropy = death by a thousand silent regressions.

---

## 8. Three-tier boundaries (always / ask-first / never)

Defined in detail in `constitution.md`. Summary:

- **Always do** — automated, no permission needed (run tests, lint)
- **Ask first** — proposed and human-approved (new dependency, schema change,
  deployment decision)
- **Never do** — hard stops (commit secrets, bypass hooks, delete tests to make CI
  green)

Boundaries shift the dangerous decisions LEFT (to design time), where the cost of
saying "no" is low.

---

## 9. Constitution as law

`constitution.md` (repo root) is the law of the project. **All agents read it at
session start.** No agent may violate it without explicit human escalation.

The constitution covers what is project-specific (stack pin, mandatory patterns,
never-do list). This methodology document covers what is method-universal.

When they conflict (rare): the constitution wins for project-specific concerns; this
document wins for methodology mechanics.

---

## 10. Living documents

Specs, plans, tasks, and the constitution all live in **version control** alongside
code. They are:

- **Reviewed** like code, before merge
- **Diffed** to show intent change
- **Loaded into agent context at session start**, not pasted into chat
- **Updated when behavior changes** — code is downstream, not the source of truth

If the chat history is your project memory, you have already lost. Persistent files
in the repo are the system of record.

---

## 11. Anti-patterns to avoid

| Anti-pattern | Why it's bad |
|---|---|
| Skipping clarification gate | Agent invents details, produces convincing-but-wrong code |
| Mixing `when` and `if` in EARS | Agent generates wrong control flow for error paths |
| Tasks larger than 1-3 files | PRs become unreviewable; drift hides in the diff |
| "While I'm here" refactors | Breaks traceability between spec and code |
| Patching bugs in code without updating spec | Patchwork entropy; bug returns when next agent reads old spec |
| Generic specs ("make it fast") | Agent picks defaults that don't match your actual rules |
| Constitution as wishlist instead of enforced rules | Agent reverts to "average of the internet" defaults |
| Mocking the database in tests | Mock-vs-real divergence hides real bugs |

---

## 12. Quick lookup

- **What is SDD?** → §1, §2
- **How do I block guessing?** → §3 (Clarification gate)
- **How do I write requirements?** → §4 (EARS)
- **How do I split work into tasks?** → §5 (Atomic decomposition)
- **What if I need to touch an out-of-scope file?** → §6 (Drift rule)
- **How do bugs work in SDD?** → §7 (Spec-first)
- **What can an agent do automatically?** → §8 (Boundaries) + `constitution.md`
- **Where do project-specific rules live?** → `constitution.md`
- **How do I start a new feature?** → Use templates in `docs/sdd-templates/`
