from app.agent.prompts.current import SYSTEM_PROMPT


def test_system_prompt_is_non_empty():
    assert isinstance(SYSTEM_PROMPT, str)
    assert SYSTEM_PROMPT.strip() != ""


def test_system_prompt_documents_all_three_tool_names():
    assert "search_products" in SYSTEM_PROMPT
    assert "get_product_details" in SYSTEM_PROMPT
    assert "get_delivery_estimate" in SYSTEM_PROMPT


def test_system_prompt_instructs_declining_off_topic_requests():
    assert "decline" in SYSTEM_PROMPT.lower()
    assert "outside this glasses catalog" in SYSTEM_PROMPT.lower()
