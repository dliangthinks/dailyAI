from abc import ABC, abstractmethod

class BaseSummarizerAdapter(ABC):
    """Abstract base class for content summarization adapters."""

    @abstractmethod
    def summarize(self, content: str, config: dict) -> str:
        """Summarizes the given content.

        Args:
            content: The text content to summarize.
            config: Dictionary containing specific configuration for this adapter
                    (e.g., API keys, model selection, summary length constraints).

        Returns:
            The summarized text.
        """
        pass 