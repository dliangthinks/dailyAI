import os
import logging
from openai import OpenAI, APIError # Import APIError for specific handling
from .base_tts_adapter import BaseTTSAdapter
from pathlib import Path # Used in example, though output_filename is passed in

class DeepInfraTTSAdapter(BaseTTSAdapter):
    """Adapter for DeepInfra's TTS API (using OpenAI client library)."""

    def __init__(self):
        self.client = None
        self.api_key = os.environ.get("DEEPINFRA_TOKEN")
        # logging.debug(f"Read DEEPINFRA_TOKEN from env: {'Exists' if self.api_key else 'MISSING'}") # Removed debug
        self.base_url = "https://api.deepinfra.com/v1/openai"
        
        if not self.api_key:
            logging.error("DEEPINFRA_TOKEN environment variable not set. DeepInfraTTSAdapter cannot be initialized.")
            return # Cannot proceed without API key

        try:
            self.client = OpenAI(base_url=self.base_url, api_key=self.api_key)
            logging.info("DeepInfra TTS client initialized successfully.")
            # Optional: Add a test call here if DeepInfra has a simple endpoint (like list models)
        except Exception as e:
            logging.error(f"Failed to initialize DeepInfra TTS client: {e}", exc_info=True)
            self.client = None

    def synthesize_speech(self, text: str, output_filename: str, config: dict) -> None:
        """Synthesizes speech using DeepInfra TTS and saves to MP3 file."""
        if not self.client:
            logging.error("DeepInfra TTS client not initialized. Cannot synthesize speech.")
            return

        # Get DeepInfra specific config (model, voice)
        # Config values are expected to be set in config.yaml
        tts_config = config.get('services', {}).get('deepinfra_tts', {})
        model = tts_config.get('model') # No default
        voice = tts_config.get('voice') # No default

        # Validate required config
        if not model or not voice:
            logging.error("DeepInfra TTS configuration missing required 'model' or 'voice' in services.deepinfra_tts section. Cannot synthesize.")
            return

        # DeepInfra API doesn't seem to support 'speed' directly in the OpenAI compatibility layer

        logging.info(f"Requesting TTS from DeepInfra (model: {model}, voice: {voice}) for output: {output_filename}")
        # logging.debug(f"DeepInfra TTS Input Text (first 500 chars): {text[:500]}") # Removed debug
        if not text or not text.strip():
             logging.error("Input text for TTS is empty or whitespace. Skipping API call.")
             return

        try:
            # Use the streaming context manager as per example
            with self.client.audio.speech.with_streaming_response.create(
                model=model,
                voice=voice,
                input=text,
                response_format="mp3" # Assuming mp3 is desired
            ) as response:
                logging.info(f"Received TTS streaming response from DeepInfra. Saving to {output_filename}")
                # Stream the binary audio content to the specified file
                response.stream_to_file(output_filename)
            
            logging.info(f"Successfully saved DeepInfra TTS audio to {output_filename}")

        except APIError as e:
            # Handle API errors specifically if possible (e.g., rate limits, invalid model)
            logging.error(f"DeepInfra TTS API error: {e.status_code} - {e.message}", exc_info=True)
        except Exception as e:
            logging.error(f"Error during DeepInfra TTS synthesis: {e}", exc_info=True) 