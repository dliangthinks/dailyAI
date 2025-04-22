from abc import ABC, abstractmethod

class BaseNewsAdapter(ABC):
    """Abstract base class for all news source adapters."""

    @abstractmethod
    def fetch_candidates(self, config: dict) -> list[dict]:
        """Fetches candidate articles/papers based on the provided config.

        Args:
            config: Dictionary containing specific configuration for this adapter 
                    (e.g., search terms, API keys, feed URLs).

        Returns:
            A list of dictionaries, where each dictionary represents a candidate
            and should ideally contain keys like 'title', 'url', 'source'.
        """
        pass 