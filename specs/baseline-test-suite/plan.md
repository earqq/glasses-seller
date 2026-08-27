# Plan: Baseline Test Suite

## Architecture rationale

The suite mirrors `app/`'s structure 1:1 under `tests/` so each source file maps to
exactly one predictable test file — no guessing where coverage for a given module
lives. Two small, shared pieces of test-support code do all the "faking":

- **`FakeProductRepository`** (in-memory, structurally satisfies the
  `ProductRepository` Protocol) — per Article 6, this replaces mocking Motor for
  every agent/tool/graph test. Only `mongo_repository.py`'s own test file touches a
  Mongo-collection-shaped stub, and that stub is local and minimal (constitution's
  explicit exception, not a general framework).
- **`StubChatModel`** — a `BaseChatModel` subclass (via `langchain_core`'s existing
  `FakeMessagesListChatModel`) so the full `agent -> tools -> agent` loop can be
  driven end-to-end without ever importing or calling a real provider SDK. This is
  what the new `build_graph(..., llm=...)` parameter exists to make possible.

Both are real implementations of the interfaces they stand in for (a real
`ProductRepository`-shaped class; a real `BaseChatModel` subclass), not `unittest.mock.Mock`
objects — this is deliberately consistent with Article 6's "prefer a fake ... over
mocking" and avoids the mock-vs-real drift risk called out in the methodology's
anti-patterns list.

**Why `FakeMessagesListChatModel` as the base instead of a fully hand-rolled stub**:
it is already installed (`langchain_core.language_models.fake_chat_models`, a
transitive dependency of `langchain-anthropic`/`langgraph` — confirmed present at
`.venv/lib/python3.14/site-packages/langchain_core/language_models/fake_chat_models.py`),
already implements `_generate`/async `ainvoke`/response-cycling correctly (it's
library code, not code we'd need to maintain), and is a genuine `BaseChatModel`
subclass. Its only gap for our purposes: `BaseChatModel.bind_tools()` raises
`NotImplementedError` by default (verified by reading
`langchain_core/language_models/chat_models.py`), and `FakeMessagesListChatModel`
doesn't override it. `graph.py` unconditionally calls `.bind_tools(tools)` on
whatever LLM it's given, so the stub needs a `bind_tools` that no-ops. Since the test
pre-scripts each `AIMessage` response (including any `tool_calls` payload) directly,
the stub never needs `bind_tools` to actually do anything with the tool schemas — it
can simply return `self`. This keeps the hand-rolled surface to one ~3-line method
override, minimizing drift risk against the real `BaseChatModel` interface.

**Alternative considered and rejected**: a fully hand-rolled `BaseChatModel` subclass
from scratch. Rejected because it would duplicate logic
(`_generate`/response-cycling/async wrapping) that `FakeMessagesListChatModel`
already provides and tests, for no benefit — more hand-rolled surface means more
drift risk, which cuts against the plan gate's risk-minimization goal.

## Files affected

**Production code (one file, the sole sanctioned behavior change):**

- `app/agent/graph.py` — `build_graph(repository, checkpointer, llm: BaseChatModel |
  None = None)`. Body changes from `llm = build_llm(settings).bind_tools(tools)` to
  `chat_model = (llm or build_llm(settings)).bind_tools(tools)`, and the local name
  used inside `agent_node`'s closure updates accordingly. No other line changes.

**Configuration (one file):**

- `pyproject.toml` — add:
  ```toml
  [tool.pytest.ini_options]
  asyncio_mode = "auto"
  testpaths = ["tests"]
  ```
  `asyncio_mode = "auto"` lets `async def test_...` functions run without a
  `@pytest.mark.asyncio` decorator on every one (proportional — nearly every test in
  this suite is async, since every repository/tool/graph method is a coroutine).

**New test-support files:**

- `tests/conftest.py` — sets the 7 required `Settings` env vars via
  `os.environ.setdefault(...)` at **module import time** (not inside a fixture), so
  they are present in `os.environ` before any test module in `tests/` gets imported
  and transitively imports `app.core.config` (which constructs the module-level
  `settings = Settings()` singleton at import time). Placeholder values are
  obviously-fake strings (e.g. `"test-anthropic-key"`,
  `"mongodb://localhost:27017"`, `"test-db"`, `"test-whatsapp-token"`, etc.) —
  pydantic-settings' precedence (env vars > `.env` file) means these always win over
  any local `.env`, so the suite is deterministic regardless of what a developer has
  in their untracked `.env`.
- `tests/support.py` — `FakeProductRepository`, `make_product()` factory, and
  `StubChatModel`. Plain importable classes/functions, not pytest fixtures — kept
  separate from `conftest.py` so any test module can construct custom instances
  (e.g. a graph test that needs a specific two-response script) without being forced
  through one fixed fixture shape.

**New test files (one per in-scope module, mirroring `app/`):**

```
tests/
  conftest.py
  support.py
  core/
    test_config.py
  catalog/
    test_schemas.py
    test_repository_protocol.py
    test_mongo_repository.py
  agent/
    test_llm.py
    test_state.py
    test_prompts.py
    test_graph.py
    tools/
      test_search_products.py
      test_get_product_details.py
      test_get_delivery_estimate.py
  api/
    test_chat.py
```

No `__init__.py` files — every test module basename is unique across the tree, so
pytest's default "prepend" import mode resolves them without ambiguity; `tests/` and
`app/agent/tools/` (which also has no `__init__.py`) both already work as implicit
namespace packages under Python 3.12+.

## Concrete test-support designs

### `tests/support.py::FakeProductRepository`

```python
class FakeProductRepository:
    """In-memory ProductRepository test double. Structurally satisfies
    app.catalog.repository.ProductRepository — same three async method
    signatures, no inheritance needed (Protocol is structural)."""

    def __init__(self, products: list[Product] | None = None):
        self._products = list(products or [])

    async def search(self, query: str, limit: int = 5) -> list[Product]:
        q = query.lower()
        matches = [
            p for p in self._products
            if q in p.name.lower() or q in p.brand.lower() or q in p.category.lower()
        ]
        return matches[:limit]

    async def get_by_id(self, product_id: str) -> Product | None:
        return next((p for p in self._products if p.id == product_id), None)

    async def get_delivery_estimate(self, product_id: str) -> int | None:
        product = await self.get_by_id(product_id)
        return product.delivery_estimate_days if product else None
```

`make_product(**overrides) -> Product` supplies sensible defaults for every required
`Product` field so individual tests only specify what they care about (e.g.
`make_product(id="1", name="Aviator Classic", delivery_estimate_days=3)`).

### `tests/support.py::StubChatModel`

```python
from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel


class StubChatModel(FakeMessagesListChatModel):
    """FakeMessagesListChatModel plus a no-op bind_tools, so it satisfies
    graph.py's `llm.bind_tools(tools)` call. Responses must already carry any
    desired `tool_calls` — this stub never generates them itself."""

    def bind_tools(self, tools, *, tool_choice=None, **kwargs):
        return self
```

Used in `test_graph.py` like:

```python
llm = StubChatModel(responses=[
    AIMessage(content="", tool_calls=[
        {"name": "search_products", "args": {"query": "aviators"}, "id": "call_1"}
    ]),
    AIMessage(content="We have the Aviator Classic in stock."),
])
graph = build_graph(fake_repository, MemorySaver(), llm=llm)
```

`MemorySaver` (from `langgraph.checkpoint.memory`, already installed as part of
`langgraph`) is the checkpointer — no new dependency, and it satisfies `build_graph`'s
`checkpointer` argument without touching real Mongo.

### `tests/catalog/test_mongo_repository.py` — local Motor-collection stub

Small, file-local, not exported from `support.py` (per the constitution's explicit
carve-out: a *lightweight* stub is fine, a shared mocking framework is not):

```python
class _StubCollection:
    def __init__(self, find_result=None, find_one_result=None):
        self._find_result = find_result or []
        self._find_one_result = find_one_result

    def find(self, filter):
        return self

    def limit(self, n):
        return self

    async def to_list(self, length):
        return self._find_result

    async def find_one(self, filter, projection=None):
        return self._find_one_result
```

`MongoProductRepository({"products": _StubCollection(...)})` works directly — the
repository's `__init__` does `db["products"]`, and a plain `dict` satisfies that
without needing a fake "database" class at all.

## Risks

| Risk | Detection | Rollback |
|---|---|---|
| `StubChatModel`/`FakeMessagesListChatModel` drifts from the real `BaseChatModel` interface as `langchain_core` is upgraded (e.g. a future required abstract method) | `uv run pytest tests/agent/test_graph.py` starts failing with a `TypeError`/`NotImplementedError` on a `langchain_core` version bump; caught by `scripts/verify.sh` on the next run | Pin `langchain-core`/`langchain-anthropic` transitively via `uv.lock`; if a real drift occurs, widen `StubChatModel`'s override surface in `tests/support.py` only — no production code touched |
| `_StubCollection` diverges from real `motor` cursor/collection semantics (e.g. real `find()` supports chaining beyond `.limit()`, or `find_one` argument order differs) and hides a real Motor-layer bug | Explicitly documented as a known, accepted gap in `spec.md`'s do-not list — no silent claim of full coverage; a future dedicated Mongo-integration-test spec would close this gap if ever prioritized | Delete `_StubCollection`-based assertions in `test_mongo_repository.py` without touching production code; they test-double a boundary, not `mongo_repository.py` itself |
| `asyncio_mode = "auto"` in `pyproject.toml` silently changes collection behavior for any *future* sync test that happens to be named `async def test_...` by mistake (unlikely, but a footgun) | `ruff`/`pytest` would report the test as skipped/errored rather than silently passing — `scripts/verify.sh` catches it | Revert `asyncio_mode` to `"strict"` and add `@pytest.mark.asyncio` explicitly to the (few) async tests; purely a config revert, no test logic changes needed |
| Env vars set in `tests/conftest.py` via `os.environ.setdefault` leak into a developer's local shell session if tests are run via `python -m pytest` in an interactive shell rather than `uv run pytest` | Not actually possible — `os.environ.setdefault` inside the *test process* only affects that subprocess's environment, never the parent shell; noted here only to rule the concern out explicitly | N/A |
| `build_graph`'s new `llm` parameter is accidentally treated as license to also inject a fake repository via a similar env-based backdoor in production code | Code review of the single-line diff in `app/agent/graph.py` against this plan's exact before/after snippet | Revert `app/agent/graph.py` to its pre-change state (`git diff` is a 3-line change, trivially revertable) |

## Quickstart (verification, ≤ 6 steps)

1. `uv sync` — no new dependencies to fetch, confirms lockfile is untouched.
2. `uv run ruff check .` — lint passes on all new test files and the one-line
   `graph.py` change.
3. `uv run pytest tests/agent/test_graph.py -v` — confirms the full ReAct loop
   (tool-call path and direct-answer path) passes against the `StubChatModel`.
4. `uv run pytest -v` — full suite passes, one test per behavioral rule in
   `spec.md`.
5. `grep -rn "app.main" tests/` — confirms zero matches (lifespan deferral
   respected).
6. `bash scripts/verify.sh` — the canonical, single gate; exits 0.

## Constitution compliance

- [x] **Article 1** (stack pin) — no `uv add`; `pyproject.toml`'s only change is a
      `[tool.pytest.ini_options]` config block, not a dependency.
- [x] **Article 2** (architecture) — `graph.py` still depends only on
      `BaseChatModel` (the new parameter is typed as such); tool tests exercise the
      `make_x_tool(repository)` factory pattern as-is; repository tests respect the
      Protocol boundary (no test reaches into `MongoProductRepository` internals
      beyond its two documented `@staticmethod`s).
- [x] **Article 3** (data boundary) — `_to_object_id`/`_to_product` tests are the
      explicit proof that `ObjectId` never surfaces above the repository as anything
      but `str`.
- [x] **Article 4** (agent tools) — each tool tested via its factory, asserting the
      `str`-only return contract (never a raw `Product`).
- [x] **Article 5** (agent scope) — `prompts.py` guardrail-text test only; no attempt
      to assert live model behavior.
- [x] **Article 6** (testing) — fakes over Motor-mocking everywhere except one
      explicitly-scoped, small local stub; `scripts/verify.sh` is the sole
      verification command referenced throughout; every `shall not` in `spec.md` has
      a paired negative test (enumerated in `tasks.md`).
- [x] **Article 7** (never-do) — no test deletion/weakening; no destructive git ops.
- [x] **Article 8** (ask-first gate) — zero new dependencies (confirmed:
      `FakeMessagesListChatModel` and `MemorySaver` are both already-installed,
      transitive); zero schema changes; zero new integrations.
- N/A **Article 9** — `constitution.md` untouched.
