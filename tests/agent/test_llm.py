from langchain_core.language_models import BaseChatModel

from app.agent.llm import build_llm
from app.core.config import settings


def test_build_llm_returns_configured_chat_model_without_network_call():
    llm = build_llm(settings)

    assert isinstance(llm, BaseChatModel)
    assert llm.model == "claude-sonnet-5"
    assert llm.anthropic_api_key.get_secret_value() == settings.anthropic_api_key
