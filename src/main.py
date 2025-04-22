import yaml
import os
import logging
import importlib # Added for dynamic loading
import re # Import regex for review file parsing
from dotenv import load_dotenv
# from src.adapters import GNewsAdapter, ArxivAdapter # Example specific adapters
# from src.adapters import ElevenLabsTTSAdapter # Example specific adapter
# from src.adapters import OpenAISummarizer # Example specific adapter
# from src.adapters import S3StorageAdapter # Example specific adapter
# Import specific adapters that will be instantiated
from src.adapters import (
    # BaseNewsAdapter, BaseSummarizerAdapter, BaseTTSAdapter, BaseStorageAdapter # Base classes not usually needed here
    OpenAITTSAdapter, LocalStorageAdapter, GNewsAdapter, OpenAISummarizerAdapter,
    DeepInfraTTSAdapter # Added
    # Add GNewsAdapter, ArxivAdapter, OpenAISummarizerAdapter etc. as they are implemented
)
from newspaper import Article, ArticleException # Added for content fetching

# Configure logging early
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Load environment variables FIRST, from .env in the project root
# Construct path relative to this file (src/main.py) -> project root
# dotenv_path = os.path.join(os.path.dirname(__file__), '..', '.env') 
# Let dotenv find the file automatically by searching up from the current working dir
loaded = load_dotenv(verbose=True, override=True) # Use override=True just in case
logging.info(f".env file load attempt completed. Result: {loaded}") # Adjusted log message
# Add a check immediately after loading
gnews_key_check_global = os.environ.get("GNEWS_API_KEY")
openai_key_check_global = os.environ.get("OPENAI_API_KEY")
logging.debug(f"DEBUG GLOBAL: GNEWS_API_KEY after load_dotenv: {'Exists' if gnews_key_check_global else 'MISSING'}")
logging.debug(f"DEBUG GLOBAL: OPENAI_API_KEY after load_dotenv: {'Exists' if openai_key_check_global else 'MISSING'}")

# --- Configuration Loading ---
def load_configuration(config_path='config.yaml'):
    """Loads the YAML configuration file."""
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        return config
    except FileNotFoundError:
        logging.error(f"Configuration file not found at {config_path}")
        return None
    except yaml.YAMLError as e:
        logging.error(f"Error parsing configuration file {config_path}: {e}")
        return None

def setup_logging(config):
    """Configures logging based on the loaded configuration."""
    log_level = config.get('logging', {}).get('level', 'INFO').upper()
    log_format = config.get('logging', {}).get('format', '%(asctime)s - %(levelname)s - %(message)s')
    # TODO: Add optional file logging based on config['paths']['log_file']
    logging.basicConfig(level=log_level, format=log_format)


# --- Core Workflow Steps (Placeholders/Needs Implementation) ---
def fetch_candidates(config, news_adapters):
    """Fetches candidates from all configured news sources up to a global limit."""
    logging.info("Starting candidate fetching...")
    all_candidates = []
    news_sources_config = config.get('news_sources', [])
    
    # Get the global limit and GNews query from the main config
    global_limit = config.get('max_articles_to_process', 10) # Default to 10 if not set
    gnews_query = config.get('gnews_query', '') # Get the global query
    logging.info(f"Global article limit set to: {global_limit}")
    
    for source_config in news_sources_config:
        # Stop fetching if we've already reached the global limit
        if len(all_candidates) >= global_limit:
            logging.info(f"Global article limit ({global_limit}) reached. Stopping fetch for subsequent sources.")
            break
            
        if not source_config.get('enabled', False):
            logging.debug(f"Skipping disabled news source: {source_config.get('type')}")
            continue
            
        source_type = source_config.get('type')
        adapter = news_adapters.get(source_type)
        
        if adapter:
            # Inject the global GNews query if this is the GNews adapter
            if source_type == 'gnews':
                source_config['query'] = gnews_query # Use the global query
                # Calculate remaining limit for this specific adapter call
                adapter_limit = global_limit - len(all_candidates)
                source_config['max_results'] = adapter_limit 
                logging.debug(f"Using global query for GNews: '{gnews_query}'")
                logging.debug(f"Setting GNews adapter max_results to: {adapter_limit}")
            # TODO: Add similar logic if other adapters need global query/limits
            
            logging.info(f"Fetching candidates from {source_type}...")
            try:
                # Pass the main config down, adapter should pull its specific section if needed
                # And source_config for adapter-specific params (like enabled flag)
                candidates = adapter.fetch_candidates(config, source_config) # Pass main config here
                
                # Add fetched candidates, respecting the global limit
                num_to_add = global_limit - len(all_candidates)
                added_candidates = candidates[:num_to_add]
                all_candidates.extend(added_candidates)
                
                logging.info(f"Fetched {len(candidates)} candidates from {source_type}. Added {len(added_candidates)} to list (Total: {len(all_candidates)}/{global_limit}).")
            except Exception as e:
                logging.error(f"Error fetching from {source_type}: {e}", exc_info=True)
        else:
            logging.warning(f"No adapter found or configured for news source type: {source_type}")
            
    logging.info(f"Finished fetching. Total candidates collected: {len(all_candidates)}")
    # Return only up to the global limit (might be redundant due to checks above, but safe)
    return all_candidates[:global_limit]

# --- generate_review_file function removed --- 

# --- process_review_file function removed ---

def fetch_full_content(items):
    """Fetches full content for selected items using newspaper3k."""
    logging.info("Fetching full content for selected items...")
    
    fetched_items = []
    for item in items:
        # Only fetch if content is explicitly None or missing
        if item.get('content') is None:
             url = item.get('url')
             title = item.get('title', 'Unknown Item') # For logging
             if url and (url.startswith('http://') or url.startswith('https://')):
                 logging.debug(f"Attempting to fetch content for: {title} ({url})")
                 try:
                     article = Article(url)
                     # Download without the unsupported timeout argument
                     article.download() 
                     article.parse()
                     item['content'] = article.text 
                     
                     if not item['content']: # Handle cases where parse yields nothing
                         item['content'] = f"Could not extract content for {title}. URL: {url}"
                         logging.warning(f"Content extraction returned empty for: {title} ({url})")
                     else:
                         logging.debug(f"Successfully fetched content for: {title}")
                         
                 except ArticleException as e:
                     logging.warning(f"Newspaper3k failed to download/parse {title} ({url}): {e}")
                     item['content'] = f"Error fetching/parsing content for {title}. URL: {url}" # Specific error
                 except Exception as e:
                     # Catch other potential errors (e.g., network issues, timeouts)
                     logging.warning(f"Failed to fetch content for {title} ({url}): {e}", exc_info=True)
                     item['content'] = f"Error fetching content for {title}. URL: {url}"
             else:
                item['content'] = f"No content available (Invalid or missing URL) for {title}."
                logging.warning(f"Skipping content fetch for item without valid URL: {title}")
        else:
             logging.debug(f"Content already present for {item.get('title')}, skipping fetch.")
        
        fetched_items.append(item) # Append item regardless of fetch success
             
    return fetched_items

def summarize_content(items_with_content, summarizer_adapter, config):
    """Summarizes the content of selected items."""
    logging.info("Summarizing content...")
    summarized_items = []
    if not summarizer_adapter:
        logging.error("Summarizer adapter not available. Cannot summarize content.")
        # Return items without summaries, clearly marked
        for item in items_with_content:
             item['summary'] = item.get('content', 'ERROR: Summarization skipped - Adapter not configured.')
             summarized_items.append(item)
        return summarized_items
        
    for item in items_with_content:
        content_to_summarize = item.get('content')
        title = item.get('title', 'Unknown Item') # For logging
        
        # Avoid summarizing errors or placeholders if possible
        if content_to_summarize and not content_to_summarize.startswith(("Placeholder content", "Error fetching content", "Could not extract content", "No content available")):
            try:
                logging.debug(f"Summarizing: {title}")
                # Pass the main config; adapter should pull its specific section
                summary = summarizer_adapter.summarize(content_to_summarize, config) 
                item['summary'] = summary
                logging.debug(f"Summary generated for: {title}")
            except Exception as e:
                logging.error(f"Error summarizing item '{title}': {e}", exc_info=True)
                item['summary'] = f"ERROR: Summarization failed for {title}."
        elif not content_to_summarize:
             logging.warning(f"No content found to summarize for {title}")
             item['summary'] = f"Skipped: No content available to summarize for {title}."
        else:
             logging.warning(f"Skipping summarization for placeholder/error content: {title}")
             item['summary'] = f"Skipped: Content was placeholder or error for {title}."
             
        summarized_items.append(item) # Always append the item
             
    logging.info("Content summarization complete.")
    return summarized_items

def save_summaries_to_markdown(summarized_items: list[dict], filepath: str):
    """Saves the list of summarized items to a Markdown file."""
    logging.info(f"Saving summaries to Markdown file: {filepath}")
    try:
        # Ensure directory exists
        dir_name = os.path.dirname(filepath)
        if dir_name:
            os.makedirs(dir_name, exist_ok=True)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("# AI Daily Digest Summaries\n\n")
            if not summarized_items:
                f.write("No items were summarized.\n")
                logging.warning("No summarized items to save.")
                return

            for i, item in enumerate(summarized_items):
                title = item.get('title', 'No Title')
                source = item.get('source', 'Unknown Source')
                url = item.get('url', '#')
                summary = item.get('summary', 'No summary available.')

                # Basic Markdown formatting
                f.write(f"## {i+1}. {title}\n\n")
                f.write(f"**Source:** {source}\n")
                f.write(f"**URL:** [{url}]({url})\n\n")
                f.write(f"**Summary:**\n{summary}\n\n")
                f.write("---\n\n")
        
        logging.info(f"Successfully saved summaries to {filepath}")

    except Exception as e:
        logging.error(f"Error saving summaries to Markdown file {filepath}: {e}", exc_info=True)

def synthesize_audio(summarized_items, tts_adapter, config, output_dir):
    """Synthesizes audio from summaries into a single file."""
    logging.info("Synthesizing audio...")
    if not tts_adapter:
        logging.error("TTS adapter not available. Cannot synthesize audio.")
        return None
        
    # Combine summaries into a single text blob for TTS
    full_text_to_synthesize = "" 
    valid_items_count = 0
    for i, item in enumerate(summarized_items):
        title = item.get('title', f'Item {i+1}')
        source = item.get('source', 'Unknown source')
        summary = item.get('summary', 'No summary available.')
        
        # Only include items with actual summaries (avoiding errors/placeholders)
        if summary and not summary.startswith(("ERROR:", "Skipped:")):
            full_text_to_synthesize += f"Next item: {title} from {source}.\n{summary}\n\n" 
            valid_items_count += 1
        else:
            logging.warning(f"Skipping item '{title}' from audio synthesis due to missing/failed summary.")
        
    if not full_text_to_synthesize.strip():
        logging.warning("No valid text content available to synthesize after filtering.")
        return None
        
    logging.info(f"Synthesizing combined text from {valid_items_count} items.")
    # Define output filename
    # Consider adding date/time to filename?
    audio_filename = "ai_daily_digest.mp3" 
    audio_filepath = os.path.join(output_dir, audio_filename)

    try:
        # Pass the main config; adapter should pull its specific section
        tts_adapter.synthesize_speech(full_text_to_synthesize, audio_filepath, config)
        logging.info(f"Audio synthesis call complete for {audio_filepath}")
        # Check if file exists after synthesis attempt
        if os.path.exists(audio_filepath):
             logging.info(f"Confirmed audio file exists: {audio_filepath}")
             return audio_filepath
        else:
             # This might happen if the API call succeeds but returns no data, or file ops fail
             logging.error(f"TTS adapter did not create the expected output file: {audio_filepath}")
             return None
    except Exception as e:
        # Catch exceptions from the synthesize_speech call itself
        logging.error(f"Error during audio synthesis call: {e}", exc_info=True)
        return None

def upload_audio(filepath, storage_adapter, config):
    """Uploads the generated audio file using the configured storage adapter."""
    if not storage_adapter:
        logging.error("Storage adapter not available. Cannot upload audio.")
        return None
    if not filepath or not os.path.exists(filepath):
        logging.error(f"Audio file path invalid or file does not exist: '{filepath}'. Cannot upload.")
        return None
        
    logging.info(f"Uploading audio file {filepath}...")
    # Use filename as destination name/key in storage
    destination_blob_name = os.path.basename(filepath) 
    
    try:
        # Pass the main config; adapter should pull its specific section
        upload_identifier = storage_adapter.upload_file(filepath, destination_blob_name, config)
        if upload_identifier:
            logging.info(f"Audio uploaded successfully. Identifier: {upload_identifier}")
            return upload_identifier
        else:
            # Adapter succeeded but returned no identifier (might be ok for local)
            logging.warning("Storage adapter completed upload but did not return an identifier.")
            return filepath # Return local path as identifier for local storage
    except Exception as e:
        logging.error(f"Error during audio upload: {e}", exc_info=True)
        return None

# --- Adapter Instantiation --- 

# Map adapter config names (keys) to actual adapter classes (values)
ADAPTER_MAP = {
    # News Adapters
    'gnews': GNewsAdapter,
    # 'arxiv': ArxivAdapter, # Commented out as requested
    # 'rss': RSSAdapter,
    
    # Summarizer Adapters
    'openai': OpenAISummarizerAdapter, # Uncommented to enable OpenAI summarizer
    # 'gemini': GeminiSummarizerAdapter,
    
    # TTS Adapters
    'openai_tts': OpenAITTSAdapter,
    'deepinfra_tts': DeepInfraTTSAdapter, # Added
    # 'elevenlabs': ElevenLabsTTSAdapter,
    # 'google_tts': GoogleTTSAdapter,
    
    # Storage Adapters
    'local': LocalStorageAdapter,
    # 's3': S3StorageAdapter,
    # 'gcs': GCSStorageAdapter,
    # 'vercel_blob': VercelBlobStorageAdapter,
}

def get_adapters(config):
    """Instantiates the required adapters based on config."""
    adapters_config = config.get('adapters', {})
    services_config = config.get('services', {})
    
    news_adapters = {}
    summarizer_adapter = None
    tts_adapter = None
    storage_adapter = None

    # Instantiate News Adapters based on news_sources config
    news_sources_config = config.get('news_sources', [])
    for source_config in news_sources_config:
        source_type = source_config.get('type')
        # Instantiate only once per type, even if listed multiple times w/ different configs
        if source_type and source_type not in news_adapters: 
            AdapterClass = ADAPTER_MAP.get(source_type)
            if AdapterClass:
                try:
                    # Adapters are expected to handle their own specific config lookup
                    # or API key loading within their methods if needed.
                    news_adapters[source_type] = AdapterClass() 
                    logging.info(f"Successfully instantiated news adapter: {source_type}")
                except Exception as e:
                    logging.error(f"Failed to instantiate news adapter '{source_type}': {e}", exc_info=True)
            else:
                logging.warning(f"Adapter class not found in ADAPTER_MAP for news source type: '{source_type}'")

    # Instantiate Summarizer Adapter
    summarizer_type = adapters_config.get('summarizer')
    if summarizer_type:
        AdapterClass = ADAPTER_MAP.get(summarizer_type)
        if AdapterClass:
            try:
                summarizer_adapter = AdapterClass()
                logging.info(f"Successfully instantiated summarizer adapter: {summarizer_type}")
            except Exception as e:
                 logging.error(f"Failed to instantiate summarizer adapter '{summarizer_type}': {e}", exc_info=True)
        else:
            logging.warning(f"Adapter class not found in ADAPTER_MAP for summarizer type: '{summarizer_type}'")
            
    # Instantiate TTS Adapter
    tts_type = adapters_config.get('tts')
    if tts_type:
        AdapterClass = ADAPTER_MAP.get(tts_type)
        if AdapterClass:
            try:
                tts_adapter = AdapterClass()
                logging.info(f"Successfully instantiated TTS adapter: {tts_type}")
            except Exception as e:
                 logging.error(f"Failed to instantiate TTS adapter '{tts_type}': {e}", exc_info=True)
        else:
            logging.warning(f"Adapter class not found in ADAPTER_MAP for TTS type: '{tts_type}'")

    # Instantiate Storage Adapter
    storage_type = adapters_config.get('storage')
    if storage_type:
        AdapterClass = ADAPTER_MAP.get(storage_type)
        if AdapterClass:
            try:
                storage_adapter = AdapterClass()
                logging.info(f"Successfully instantiated storage adapter: {storage_type}")
            except Exception as e:
                 logging.error(f"Failed to instantiate storage adapter '{storage_type}': {e}", exc_info=True)
        else:
            logging.warning(f"Adapter class not found in ADAPTER_MAP for storage type: '{storage_type}'")

    return news_adapters, summarizer_adapter, tts_adapter, storage_adapter

# --- Main Execution Logic ---
def main():
    # Load environment variables FIRST (still needed for API key)
    loaded = load_dotenv(verbose=True, override=True) 
    logging.info(f".env file load attempt completed. Result: {loaded}")

    # --- Load Config and Setup Logging (still needed) ---
    config = load_configuration()
    if not config:
        logging.critical("Failed to load configuration. Exiting.")
        return
    setup_logging(config)
    # logging.debug("TEST DEBUG MESSAGE FROM MAIN - Should appear if level is DEBUG") # Removed test debug log
    logging.info("AI Daily MVP script started.")

    # --- Restored Workflow Steps ---
    output_dir = config.get('paths', {}).get('output_dir', 'output')
    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError as e:
        logging.critical(f"Failed to create necessary directories: {e}. Exiting.")
        return

    news_adapters, summarizer_adapter, tts_adapter, storage_adapter = get_adapters(config)
    
    candidates = fetch_candidates(config, news_adapters)
    
    if not candidates:
        logging.warning("No news candidates fetched. Exiting.")
        return 
        
    items_to_process = candidates
    logging.info(f"Proceeding with {len(items_to_process)} fetched candidates based on config limit.")

    items_with_content = fetch_full_content(items_to_process)
    
    if not summarizer_adapter:
        logging.warning("Summarizer adapter not configured. Skipping summarization.")
        summarized_items = items_with_content # Pass content through if no summarizer
    else:
        summarized_items = summarize_content(items_with_content, summarizer_adapter, config)
        
    summary_filepath = os.path.join('data', 'summarized_digest.md') 
    save_summaries_to_markdown(summarized_items, summary_filepath)
    
    # Attempt TTS for the fetched/summarized items (number controlled by config)
    if not tts_adapter:
        logging.warning("TTS adapter not configured. Skipping audio synthesis.")
        audio_filepath = None
    elif not summarized_items:
        logging.warning("No summarized items available to synthesize audio for.")
        audio_filepath = None
    else:
         logging.info(f"Attempting to synthesize audio for {len(summarized_items)} summarized item(s)...")
         audio_filepath = synthesize_audio(summarized_items, tts_adapter, config, output_dir)

    # --- End Restored Steps ---

    # --- Direct TTS Adapter Test (Commented Out) ---
    # try:
    #     # ... test code ...
    # except Exception as e:
    #     logging.error(f"An error occurred during the direct TTS test: {e}", exc_info=True)
    # --- End Direct Test ---

    # --- Final Logging --- 
    # # Upload audio (Keep commented out)
    # ... upload logic ...

    if audio_filepath:
        logging.info(f"AI Daily MVP script finished. Summaries saved. TTS attempted (Output: {audio_filepath}). Upload skipped.")
    else:
        logging.info(f"AI Daily MVP script finished. Summaries saved. TTS skipped or failed. Upload skipped.")

if __name__ == "__main__":
    main() 