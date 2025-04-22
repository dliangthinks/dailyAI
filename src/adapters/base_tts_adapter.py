from abc import ABC, abstractmethod

class BaseTTSAdapter(ABC):
    """Abstract base class for Text-to-Speech (TTS) adapters."""

    @abstractmethod
    def synthesize_speech(self, text: str, output_filename: str, config: dict) -> None:
        """Synthesizes speech from the given text and saves it to a file.

        Args:
            text: The text content to synthesize.
            output_filename: The path (including filename) where the audio
                             (e.g., MP3) should be saved.
            config: Dictionary containing specific configuration for this adapter
                    (e.g., API keys, voice selection, audio format).
        """
        pass 