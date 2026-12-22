from abc import ABC, abstractmethod


class AIProvider(ABC):
    """
    Common interface for all AI providers.

    The rest of the application should depend on this
    interface rather than directly depending on Groq/OpenAI.
    """

    @abstractmethod
    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: type,
    ):
        """
        Generate a structured AI response.
        """
        raise NotImplementedError