# Spec: Baseline Test Suite

## Why

`app/core`, `app/catalog`, `app/agent`, and `app/api/routes/chat.py` currently have
**zero** automated test coverage, even though the application behavior they implement
already works and predates the SDD pipeline's adoption. This is a **retrofit**, not a
new feature: it does not change what the application does (with one narrow,
Architect-approved exception in `build_graph`'s signature — see below). It exists so
that `scripts/verify.sh` — the constitution's Article 6 gate — has a real suite behind
it, and so future changes to these modules get regression protection instead of a
silent "warning: no tests collected" pass-through.

Because no prior spec described these modules' behavior, this spec does **not**
invent new product/agent requirements. Acceptance criteria are framed as "a test
exists that proves X already holds," where X is the module's current, observed
behavior (read directly from source). The one exception is documented explicitly as a
behavior change, not backfilled as if it always existed.

## Scope

Test coverage for, file by file:

- `app/core/config.py` — `Settings` (required env vars, fail-fast validation)
- `app/catalog/schemas.py` — `Product` (alias `_id`/`id`, field defaults)
- `app/catalog/repository.py` — `ProductRepository` Protocol (structural conformance)
- `app/catalog/mongo_repository.py` — `MongoProductRepository` (pure helpers +
  lightly-stubbed collection behavior)
- `app/agent/llm.py` — `build_llm(settings)` (construction-only)
- `app/agent/state.py` — `AgentState` (reducer wiring)
- `app/agent/prompts.py` — `SYSTEM_PROMPT` (static content guardrails)
- `app/agent/graph.py` — `build_graph(repository, checkpointer, llm=None)` (full
  ReAct loop, driven by a fake LLM)
- `app/agent/tools/search_products.py`, `get_product_details.py`,
  `get_delivery_estimate.py` — each tool factory, in isolation
- `app/api/routes/chat.py` — the `/chat` route handler, in isolation

## One in-scope production behavior change (not a backfill)

`app/agent/graph.py::build_graph` gains a third, optional, backward-compatible
parameter: `llm: BaseChatModel | None = None`. Internally it becomes
`chat_model = (llm or build_llm(settings)).bind_tools(tools)`. This is the only
production code this spec authorizes changing. It exists solely so tests can drive
the real `agent -> tools_condition -> tools -> agent` loop against a fake
`BaseChatModel` instead of ever calling Anthropic. Per Article 2, `graph.py` already
may only depend on `BaseChatModel`, never a concrete provider — making that
dependency an explicit injectable parameter is compliant with the existing
architecture, not an extension of it.

## What (EARS requirements)

### Production behavior (the one sanctioned change)

- The system shall accept an optional `llm: BaseChatModel | None` parameter on
  `build_graph`, defaulting to `None`.
- When `llm` is omitted (or `None`), the system shall construct the chat model via
  `build_llm(settings)` exactly as it did before this change (backward compatible —
  every existing call site keeps working unmodified).
- When `llm` is provided, the system shall bind tools to and invoke that model
  instead of constructing one via `build_llm`.

### Test-existence rules (everything else — behavior is unchanged; a test now proves it)

**`app/core/config.py`**
- When all required environment variables are present, the test suite shall assert
  `Settings()` constructs successfully and each field equals its source environment
  value.
- If a required environment variable is missing, then the test suite shall assert
  constructing `Settings` raises a validation error (fail-fast, per Article 2's
  "`app/core/` — settings ... validated (fails fast) at import time").

**`app/catalog/schemas.py`**
- When a `Product` is constructed via its alias field (`_id=...`), the test suite
  shall assert `product.id` reflects that value.
- When a `Product` is constructed via its field name (`id=...`), the test suite shall
  assert construction succeeds (`populate_by_name` behavior).
- When a `Product` is constructed without `currency`, `images`, or `attributes`, the
  test suite shall assert the documented defaults (`"USD"`, `[]`, `{}`) apply.
- If a required field (e.g. `sku`) is missing, then the test suite shall assert
  construction raises a validation error.

**`app/catalog/repository.py`**
- The test suite shall assert that both `MongoProductRepository` and the test-support
  `FakeProductRepository` structurally provide `search`, `get_by_id`, and
  `get_delivery_estimate` as coroutine functions, matching the `ProductRepository`
  Protocol's shape.

**`app/catalog/mongo_repository.py`**
- The test suite shall assert `_to_object_id` returns a matching `ObjectId` for a
  valid 24-hex-character id string.
- If `_to_object_id` receives a string that is not a valid `ObjectId`, then the test
  suite shall assert it returns `None` rather than raising.
- The test suite shall assert `_to_product` maps a raw Mongo-shaped `dict` (with an
  `ObjectId` `_id`) to a `Product` whose `id` is the corresponding `str` — proving
  Article 3's boundary rule (no raw `ObjectId` above the repository).
- When `search` is called against a stubbed collection returning canned documents,
  the test suite shall assert it returns the equivalent list of `Product` objects.
- When `get_by_id` is called with a valid id against a stubbed collection returning a
  canned document, the test suite shall assert it returns the corresponding
  `Product`.
- If `get_by_id` is called with a syntactically invalid id, then the test suite shall
  assert it returns `None` without raising (end-to-end negative path, not just the
  `_to_object_id` unit case).
- When `get_delivery_estimate` is called against a stubbed collection returning a
  canned `delivery_estimate_days`, the test suite shall assert it returns that int.
- If `get_delivery_estimate`'s stubbed collection returns no document, then the test
  suite shall assert it returns `None`.

**`app/agent/llm.py`**
- When `build_llm(settings)` is called, the test suite shall assert it returns a
  `BaseChatModel` instance with `model == "claude-sonnet-5"` and the underlying API
  key equal to `settings.anthropic_api_key`, without making a network call.

**`app/agent/state.py`**
- The test suite shall assert `AgentState`'s `messages` field is annotated with the
  `add_messages` reducer (structural check). The behavioral proof that messages
  accumulate correctly across turns is covered by the `app/agent/graph.py` full-loop
  test, not duplicated here.

**`app/agent/prompts.py`**
- The test suite shall assert `SYSTEM_PROMPT` is a non-empty string containing the
  three tool names it documents and language instructing the agent to decline
  off-topic requests — a guardrail regression check, not a claim about the LLM's
  actual runtime behavior (which is untestable without a real model call, and out of
  scope here).

**`app/agent/graph.py`**
- When the fake LLM's first response contains no tool calls, the test suite shall
  assert the compiled graph terminates after one `agent` step with that response as
  the final message.
- When the fake LLM's first response contains a tool call (e.g. to
  `search_products`), the test suite shall assert the graph routes to the `tools`
  node, executes the real tool against a `FakeProductRepository`, appends the
  resulting `ToolMessage`, loops back to `agent`, and terminates with the fake LLM's
  second (final) response.
- The test suite shall assert `build_graph(repository, checkpointer)` (two positional
  args, `llm` omitted) still constructs successfully — proving the signature change
  is backward compatible — without invoking the compiled graph (so no real network
  call is ever at risk).

**`app/agent/tools/search_products.py`**
- When `search_products` is invoked and the repository returns matches, the test
  suite shall assert the tool's output lists each product's name, id, brand, price,
  and currency.
- If the repository returns no matches, then the test suite shall assert the tool
  returns exactly `"No matching products found."`.

**`app/agent/tools/get_product_details.py`**
- When `get_product_details` is invoked with an id the repository resolves, the test
  suite shall assert the output includes name, brand, price, stock, category,
  description, and images.
- If the repository resolves no product for that id, then the test suite shall assert
  the tool returns exactly `"No product found with that id."`.

**`app/agent/tools/get_delivery_estimate.py`**
- When `get_delivery_estimate` is invoked and the repository returns a day count, the
  test suite shall assert the output is `"Estimated delivery: N day(s)."` with
  correct singular/plural for both `1` and a value `> 1`.
- If the repository returns no estimate, then the test suite shall assert the tool
  returns exactly `"No delivery estimate found for that product."`.

**`app/api/routes/chat.py`**
- When `POST /chat` is called against an app whose `app.state.graph` is a fake object
  with an async `ainvoke` returning a canned state dict, the test suite shall assert
  the response is `{"reply": <last message's content>}` with status 200.
- The test suite shall assert `payload.phone_number` is passed through as
  `config={"configurable": {"thread_id": ...}}` on the `ainvoke` call (thread-per-
  sender wiring).
- If the request body is missing a required field (`message` or `phone_number`), then
  the test suite shall assert the route returns a 422 validation error (existing
  FastAPI/pydantic behavior, not new logic).

## Do-not list

- Do NOT test `app/main.py`'s `lifespan` (opening a real `AsyncIOMotorClient` +
  `MongoDBSaver`). It is thin glue with no branching logic; meaningfully testing it
  would require a live Mongo integration test, which is out of scope for this
  baseline pass. This is an explicit, visible deferral — not a silent omission.
- Do NOT invoke or import `app.main`'s `lifespan` from any test, directly or
  indirectly.
- Do NOT build a general Motor-mocking framework. `mongo_repository.py`'s
  `search`/`get_by_id`/`get_delivery_estimate` tests may use one small, local
  stub of the Motor collection interface (`find`/`find_one` returning canned values),
  scoped to that one test file — not a shared/reusable mocking layer.
- Do NOT make any real network call to Anthropic (or any LLM provider) from any test.
  `build_llm()` construction-only tests never call `.invoke`/`.ainvoke`. Every test
  that drives the graph loop uses a fake `BaseChatModel`.
- Do NOT add any new external dependency. The fake chat model is built by subclassing
  `langchain_core.language_models.fake_chat_models.FakeMessagesListChatModel`
  (already installed, transitive dep of `langchain-anthropic`/`langgraph`) and adding
  one small override; `pytest`/`pytest-asyncio`/`ruff` are already dev dependencies.
- Do NOT change the `Product` schema, the `ProductRepository` Protocol's method
  signatures, or any MongoDB document shape as part of this retrofit (Article 8).
- Do NOT change `app/agent/prompts.py`'s actual guardrail wording or agent behavior —
  only assert its existing content.
- Do NOT touch any application file other than `app/agent/graph.py` (the one
  sanctioned `llm` parameter addition) and `pyproject.toml` (pytest configuration).
  Everything else in this retrofit is new test files.
- Do NOT delete, skip, or weaken an existing test (there are none yet, but this
  applies to every subsequent change) to make `scripts/verify.sh` pass (Article 7).
- Do NOT attempt deep query-shape verification of `mongo_repository.py`'s Mongo
  queries against a live or heavily-mocked database — the lightweight stub's
  canned-return coverage is the deliberate limit; anything beyond it is a known,
  accepted gap for this baseline pass.

## Success criteria (falsifiable)

- [ ] `bash scripts/verify.sh` exits 0.
- [ ] `uv run pytest` collects at least one test per in-scope file listed in Scope
      (12 files → at least 12 passing tests, verifiable via `uv run pytest -v` output
      grouped by file).
- [ ] `uv run pytest tests/agent/test_graph.py -v` shows at least one passing test
      that exercises the `agent -> tools -> agent` loop (a `ToolMessage` appears in
      the resulting state's `messages`).
- [ ] `grep -rn "ChatAnthropic(" tests/` returns matches only inside
      `tests/agent/test_llm.py` — proving no other test constructs (or could
      accidentally invoke) a real provider-backed model.
- [ ] Running `uv run pytest` with `ANTHROPIC_API_KEY` (and the other required env
      vars) set to obviously-fake placeholder values still passes — proving no test
      depends on real credentials or network reachability.
- [ ] `app/main.py` has zero references from any file under `tests/` (`grep -rn
      "app.main" tests/` returns nothing) — proving the lifespan deferral is
      respected structurally, not just by convention.
- [ ] Every negative-path bullet in the "What" section above (invalid id, empty
      search, unresolved product id, unresolved delivery estimate, missing required
      Product field, missing required env var, missing required chat-request field)
      has at least one corresponding test that names the behavior in its test name.

## Open questions

None. All Architect-resolved trade-offs in this brief are treated as binding and
formalized as-is; no application-behavior detail needed inventing beyond what the
source files already define.

## Constitution acknowledgement

- Relevant articles:
  - **Article 1** (stack pin) — no new dependency introduced; `pytest`/
    `pytest-asyncio`/`ruff` already pinned dev dependencies.
  - **Article 2** (architecture) — `build_graph`'s new `llm` parameter keeps
    `graph.py` dependent only on `BaseChatModel`, never a concrete provider; tool
    tests respect the tool-factory pattern; repository tests respect the Protocol
    boundary.
  - **Article 3** (data access boundary) — `_to_product`/`_to_object_id` tests
    specifically prove `ObjectId` never leaks above the repository as anything but
    `str`.
  - **Article 4** (agent tools) — each tool factory tested independently, asserting
    its docstring-promised, non-overlapping behavior and its `str` return contract.
  - **Article 5** (agent scope) — `prompts.py` test asserts the off-topic-decline
    guardrail text is present; no claim made about actual model behavior.
  - **Article 6** (testing) — this entire spec is Article 6's enforcement: fakes over
    Motor-mocking, `scripts/verify.sh` as the sole verification command, a negative
    test for every `shall not`.
  - **Article 7** (never-do) — no test deletion/weakening; no destructive git
    operations implied by this spec.
  - **Article 8** (ask-first gate) — no new dependency, no schema change, no new
    integration; explicitly confirmed clean.
- N/A: **Article 9** (amendments) — this spec does not touch `constitution.md`.

## Spec gate checklist

- [x] Zero unresolved `[NEEDS CLARIFICATION]`
- [x] Every success criterion is falsifiable (concrete commands/greps/counts, not
      "works well")
- [x] Explicit do-not list present
- [x] Every behavioral rule in EARS format (`when`/`if`/`shall`, no mixing)
- [x] Relevant constitution articles acknowledged (Article 9 marked N/A)
