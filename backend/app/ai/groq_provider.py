import json
from typing import Any

from groq import Groq

from app.ai.base import AIProvider
from app.config.settings import settings


class GroqProvider(AIProvider):
    """
    Groq implementation of the AI provider.

    Used primarily for development and demonstrations.
    """

    def __init__(self) -> None:

        if not settings.groq_api_key:
            raise ValueError(
                "GROQ_API_KEY is not configured."
            )

        if not settings.groq_model:
            raise ValueError(
                "GROQ_MODEL is not configured."
            )

        self.client = Groq(
            api_key=settings.groq_api_key
        )

        self.model = settings.groq_model

    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: type,
    ):

        # Convert the Pydantic model into JSON Schema
        schema = response_schema.model_json_schema()

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": response_schema.__name__,
                    "strict": False,
                    "schema": schema,
                },
            },
            temperature=0,
        )

        content = response.choices[0].message.content

        if not content:
            raise ValueError(
                "Groq returned an empty response."
            )

        try:
            data: Any = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ValueError(
                "Groq returned invalid JSON."
            ) from exc

        # Validate the returned JSON against
        # our Pydantic schema.
        return response_schema.model_validate(data)