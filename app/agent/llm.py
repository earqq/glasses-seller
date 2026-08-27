from langchain_anthropic import ChatAnthropic
from langchain_core.language_models import BaseChatModel

from app.core.config import Settings


def build_llm(settings: Settings) -> BaseChatModel:
    return ChatAnthropic(
        model="claude-sonnet-5",
        api_key=settings.anthropic_api_key,
    )
