import os
import logging
import requests # Import requests library
# from openai import OpenAI # No longer needed
from .base_tts_adapter import BaseTTSAdapter

class OpenAITTSAdapter(BaseTTSAdapter):
    """Adapter for OpenAI's Text-to-Speech API using direct requests."""

    # __init__ removed as self.client is no longer used

    def synthesize_speech(self, text: str, output_filename: str, config: dict) -> None:
        """Synthesizes speech using direct requests to OpenAI TTS and saves to MP3 file."""
        logging.info("OpenAITTSAdapter synthesize_speech method entered (using requests).")
        
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            logging.error("OPENAI_API_KEY environment variable not set. Cannot synthesize speech.")
            return

        tts_config = config.get('services', {}).get('openai_tts', {})
        model = tts_config.get('model')
        voice = tts_config.get('voice')
        # speed = tts_config.get('speed', 1.0) # Optional speed parameter

        # Validate required config
        if not model or not voice:
            logging.error("OpenAI TTS configuration missing required 'model' or 'voice' in services.openai_tts section. Cannot synthesize.")
            return

        api_endpoint = "https://api.openai.com/v1/audio/speech"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        json_payload = {
            "model": model,
            "input": text,
            "voice": voice,
            # "response_format": "mp3" # Default is mp3
            # "speed": speed
        }

        try:
            logging.info(f"Requesting TTS from OpenAI via requests (model: {model}, voice: {voice}) to {api_endpoint}")
            if not text or not text.strip():
                 logging.error("Input text for TTS is empty or whitespace. Skipping API call.")
                 return

            with requests.post(api_endpoint, headers=headers, json=json_payload, stream=True, timeout=60) as response:
                logging.info(f"Received response status: {response.status_code}")
                if response.status_code == 200:
                    logging.info(f"Streaming TTS response content to {output_filename}")
                    with open(output_filename, 'wb') as f:
                        # Read in chunks to handle potentially large audio files
                        for chunk in response.iter_content(chunk_size=8192):
                            if chunk: # filter out keep-alive new chunks
                                f.write(chunk)
                    logging.info(f"Successfully saved TTS audio to {output_filename}")
                else:
                    # Log error details from response if not successful
                    error_content = response.text # Read text content for error messages
                    logging.error(f"OpenAI TTS API request failed with status {response.status_code}: {error_content}")
                    # Attempt to raise for status to get standard RequestException if desired
                    # response.raise_for_status() 

        except requests.exceptions.RequestException as e:
            logging.error(f"Error during OpenAI TTS requests call: {e}", exc_info=True)
        except Exception as e:
            # Catch any other unexpected errors during file writing etc.
            logging.error(f"An unexpected error occurred during TTS synthesis: {e}", exc_info=True) 