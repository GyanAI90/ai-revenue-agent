from typing import Any

from openai import OpenAI

from app.ai.base import AIProvider
from app.config.settings import settings


class OpenAIProvider(AIProvider):
    """
    OpenAI implementation of the AI provider.
    Intended for production.
    """

    def __init__(self) -> None:

        if not settings.openai_api_key:
            raise ValueError(
                "OPENAI_API_KEY is not configured."
            )

        if not settings.openai_model:
            raise ValueError(
                "OPENAI_MODEL is not configured."
            )

        self.client = OpenAI(
            api_key=settings.openai_api_key
        )

        self.model = settings.openai_model

    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: type,
    ):

        response = self.client.responses.parse(
            model=self.model,
            input=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            text_format=response_schema,
        )

        result: Any = response.output_parsed

        if result is None:
            raise ValueError(
                "OpenAI did not return structured output."
            )

        return result