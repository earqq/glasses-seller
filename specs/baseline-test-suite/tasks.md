# Tasks: Baseline Test Suite

Phase legend: A scaffolding · B data · C contracts · D logic · E wiring · F polish

- [ ] T1 [A] Add pytest-asyncio config (`asyncio_mode = "auto"`, `testpaths =
      ["tests"]`) to `pyproject.toml` — files: `pyproject.toml` — verify: `uv run
      python -c "import tomllib,pathlib; d=tomllib.loads(pathlib.Path('pyproject.toml').read_text()); assert d['tool']['pytest']['ini_options']['asyncio_mode']=='auto'"`

- [ ] T2 [A] Create `tests/conftest.py` setting the 7 required `Settings` env vars
      (`ANTHROPIC_API_KEY`, `MONGODB_URI`, `MONGODB_DB_NAME`,
      `WHATSAPP_ACCESS_TOKEN`, `WHATSAPP_PHONE_NUMBER_ID`, `WHATSAPP_APP_SECRET`,
      `WHATSAPP_VERIFY_TOKEN`) via `os.environ.setdefault(...)` at module level (must
      execute before any app import happens in any test module) — files:
      `tests/conftest.py` — verify: `uv run python -c "import tests.conftest, os;
      assert os.environ['ANTHROPIC_API_KEY'] == 'test-anthropic-key'"`

- [ ] T3 [A] Create `tests/support.py` with `FakeProductRepository`,
      `make_product(**overrides)`, and `StubChatModel` (subclasses
      `langchain_core.language_models.fake_chat_models.FakeMessagesListChatModel`,
      overrides `bind_tools` to return `self`) — files: `tests/support.py` — verify:
      `uv run python -c "import asyncio; from tests.support import
      FakeProductRepository, StubChatModel, make_product; r =
      FakeProductRepository([make_product(id='1', name='Aviator')]); assert
      asyncio.run(r.search('aviator'))[0].id == '1'"`

- [ ] T4 [B] `tests/core/test_config.py` — happy path (all required env vars present
      → `Settings()` succeeds, fields match) + negative path (a required var missing,
      with `_env_file=None`, → raises a validation error) — files:
      `tests/core/test_config.py` — verify: `uv run pytest tests/core/test_config.py -v`

- [ ] T5 [B][P] `tests/catalog/test_schemas.py` — `Product` alias (`_id` vs `id`)
      round-trip, field defaults (`currency`, `images`, `attributes`), missing
      required field raises — files: `tests/catalog/test_schemas.py` — verify: `uv
      run pytest tests/catalog/test_schemas.py -v`

- [ ] T6 [C] `tests/catalog/test_repository_protocol.py` — asserts
      `MongoProductRepository` and `FakeProductRepository` (from `tests.support`)
      both expose `search`/`get_by_id`/`get_delivery_estimate` as coroutine functions
      matching `ProductRepository`'s shape — files:
      `tests/catalog/test_repository_protocol.py` — verify: `uv run pytest
      tests/catalog/test_repository_protocol.py -v`

- [ ] T7 [C] `tests/catalog/test_mongo_repository.py` — `_to_object_id` (valid +
      invalid-id-returns-None), `_to_product` (`ObjectId` → `str` mapping), and
      `search`/`get_by_id`/`get_delivery_estimate` against a small file-local
      `_StubCollection` (including the invalid-id → `get_by_id` returns `None`
      end-to-end negative case, and the no-document → `get_delivery_estimate` returns
      `None` case) — files: `tests/catalog/test_mongo_repository.py` — verify: `uv
      run pytest tests/catalog/test_mongo_repository.py -v`

- [ ] T8 [C][P] `tests/agent/tools/test_search_products.py` — matches-found →
      formatted list; empty results → exactly `"No matching products found."` —
      files: `tests/agent/tools/test_search_products.py` — verify: `uv run pytest
      tests/agent/tools/test_search_products.py -v`

- [ ] T9 [C][P] `tests/agent/tools/test_get_product_details.py` — found → formatted
      detail block; not found → exactly `"No product found with that id."` — files:
      `tests/agent/tools/test_get_product_details.py` — verify: `uv run pytest
      tests/agent/tools/test_get_product_details.py -v`

- [ ] T10 [C][P] `tests/agent/tools/test_get_delivery_estimate.py` — found (both
      singular `1 day` and plural `N days` phrasing) → correct string; not found →
      exactly `"No delivery estimate found for that product."` — files:
      `tests/agent/tools/test_get_delivery_estimate.py` — verify: `uv run pytest
      tests/agent/tools/test_get_delivery_estimate.py -v`

- [ ] T11 [D] Add optional `llm: BaseChatModel | None = None` parameter to
      `build_graph` (`chat_model = (llm or build_llm(settings)).bind_tools(tools)`);
      add `tests/agent/test_graph.py` exercising (a) direct-answer path — no tool
      call — terminates after one `agent` step, (b) tool-call path — routes through
      `tools`, real tool executes against `FakeProductRepository`, `ToolMessage`
      appended, loops back to `agent`, terminates with the fake LLM's second
      response, and (c) `build_graph(repository, checkpointer)` with `llm` omitted
      still constructs successfully (construction-only, never invoked) — files:
      `app/agent/graph.py`, `tests/agent/test_graph.py` — verify: `uv run pytest
      tests/agent/test_graph.py -v`

- [ ] T12 [D] `tests/agent/test_llm.py` — `build_llm(settings)` returns a
      `BaseChatModel` with `model == "claude-sonnet-5"` and
      `anthropic_api_key.get_secret_value() == settings.anthropic_api_key`,
      construction-only (no `.invoke`/`.ainvoke` call anywhere in this file) —
      files: `tests/agent/test_llm.py` — verify: `uv run pytest
      tests/agent/test_llm.py -v`

- [ ] T13 [D][P] `tests/agent/test_state.py` — `AgentState`'s `messages` annotation
      carries the `add_messages` reducer (via `typing.get_type_hints(AgentState,
      include_extras=True)`) — files: `tests/agent/test_state.py` — verify: `uv run
      pytest tests/agent/test_state.py -v`

- [ ] T14 [D][P] `tests/agent/test_prompts.py` — `SYSTEM_PROMPT` is a non-empty
      string containing `"search_products"`, `"get_product_details"`,
      `"get_delivery_estimate"`, and off-topic-decline guardrail language — files:
      `tests/agent/test_prompts.py` — verify: `uv run pytest
      tests/agent/test_prompts.py -v`

- [ ] T15 [E] `tests/api/test_chat.py` — standalone `FastAPI()` app mounting
      `chat_router`, `app.state.graph` set to a fake object with an async `ainvoke`
      returning a canned `{"messages": [...]}`, driven via `TestClient`: happy path
      (200, `{"reply": ...}`, `thread_id` in the captured `ainvoke` config equals
      `phone_number`) and missing-required-field → 422. Never imports `app.main` —
      files: `tests/api/test_chat.py` — verify: `uv run pytest tests/api/test_chat.py -v`

- [ ] T16 [F] Full rollup: run `bash scripts/verify.sh`; if `ruff` flags anything in
      the test files created above, fix formatting/lint issues in place (no new
      files, no production-code edits beyond the already-approved `graph.py` change)
      — files: any subset of the `tests/*` files listed in T1–T15 (≤3 touched per
      fix, no new files) — verify: `bash scripts/verify.sh` exits 0, plus `grep -rn
      "app.main" tests/` returns nothing and `grep -rn "ChatAnthropic(" tests/`
      matches only inside `tests/agent/test_llm.py`
