from app.ai.base import AIProvider
from app.ai.groq_provider import GroqProvider
from app.ai.openai_provider import OpenAIProvider
from app.config.settings import settings


def get_ai_provider() -> AIProvider:
    """
    Return the configured AI provider.
    """

    provider = settings.ai_provider.lower().strip()

    if provider == "groq":
        return GroqProvider()

    if provider == "openai":
        return OpenAIProvider()

    raise ValueError(
        f"Unsupported AI provider: {provider}. "
        "Supported providers: groq, openai"
    )