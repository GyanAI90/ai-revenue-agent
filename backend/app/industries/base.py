from abc import ABC, abstractmethod
from typing import Any


class IndustryProfile(ABC):
    """
    Base interface that every industry profile must implement.

    An industry profile defines:
    - industry identity
    - qualification fields
    - scoring configuration
    - AI instructions
    - recommended business actions
    """

    industry_name: str
    display_name: str

    @abstractmethod
    def get_qualification_fields(self) -> list[str]:
        """Return fields that AI should extract."""
        raise NotImplementedError

    @abstractmethod
    def get_scoring_config(self) -> dict[str, int]:
        """Return scoring weights for the industry."""
        raise NotImplementedError

    @abstractmethod
    def get_system_prompt(self) -> str:
        """Return AI qualification instructions."""
        raise NotImplementedError

    @abstractmethod
    def get_recommended_actions(self) -> list[str]:
        """Return actions that staff can take."""
        raise NotImplementedError

    def get_profile_info(self) -> dict[str, Any]:
        """
        Return metadata about the industry profile.
        """
        return {
            "industry": self.industry_name,
            "display_name": self.display_name,
            "qualification_fields": self.get_qualification_fields(),
            "scoring_config": self.get_scoring_config(),
            "recommended_actions": self.get_recommended_actions(),
        }