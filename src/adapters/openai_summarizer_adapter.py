import os
import logging
from openai import OpenAI
from .base_summarizer_adapter import BaseSummarizerAdapter

class OpenAISummarizerAdapter(BaseSummarizerAdapter):
    """Adapter for summarizing content using the OpenAI API."""

    DEFAULT_PROMPT_TEMPLATE = (
        "Please summarize the following text concisely. Focus on the key findings, "
        "announcements, or core arguments. Aim for a summary suitable for a verbal digest.\n\n"
        "TEXT:\n{content}\n\nCONCISE SUMMARY:"
    )

    def __init__(self):
        try:
            self.client = OpenAI()
            # API key is read automatically from OPENAI_API_KEY env var
            logging.info("OpenAI client for summarization initialized successfully.")
        except Exception as e:
            logging.error(f"Failed to initialize OpenAI client for summarization: {e}", exc_info=True)
            self.client = None

    def summarize(self, content: str, config: dict) -> str:
        """Summarizes the given content using the configured OpenAI model."""
        if not self.client:
            logging.error("OpenAI client not initialized. Cannot summarize.")
            return "Error: Summarizer client not initialized."
        
        if not content or not isinstance(content, str) or len(content.strip()) == 0:
             logging.warning("Content provided for summarization is empty or invalid.")
             return "Error: No valid content provided for summarization."

        openai_config = config.get('services', {}).get('openai', {})
        model = openai_config.get('summarizer_model') # No default
        temperature = openai_config.get('temperature', 0.5) 
        max_tokens = openai_config.get('max_tokens', 250) # Limit summary length - Keep default for safety?
        # Get prompt template from config, or use a basic default if not provided
        default_prompt = "Summarize the following text concisely:\n\nTEXT:\n{content}\n\nSUMMARY:"
        prompt_template = openai_config.get('summarizer_prompt_template', default_prompt)

        # Validate required config
        if not model:
            logging.error("OpenAI summarization configuration missing required 'summarizer_model' in services.openai section. Cannot summarize.")
            return "Error: Summarizer model not configured."

        # Ensure content fits within model limits (this is a rough estimate, actual limits depend on tokenization)
        # A safer approach involves token counting if precision is needed.
        max_content_length = 3500 * 4 # Approx chars for ~3500 tokens
        if len(content) > max_content_length:
            logging.warning(f"Content length ({len(content)} chars) exceeds limit, truncating for summarization.")
            content = content[:max_content_length]

        formatted_prompt = prompt_template.format(content=content)

        try:
            logging.info(f"Requesting summarization from OpenAI model: {model}")
            # Using ChatCompletion is generally preferred for newer models
            response = self.client.chat.completions.create(
                model=model,
                messages=[
                    # Optional: System message to set the context/role
                    # {"role": "system", "content": "You are an expert summarizer for a news digest."}, 
                    {"role": "user", "content": formatted_prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                n=1, # We only need one summary
                stop=None # Let the model decide when to stop (or configure stop sequences)
            )
            
            summary = response.choices[0].message.content.strip()
            logging.info(f"Summarization successful (model: {model}).")
            return summary

        except Exception as e:
            logging.error(f"Error during OpenAI summarization API call: {e}", exc_info=True)
            return f"Error: Summarization failed. {e}" 