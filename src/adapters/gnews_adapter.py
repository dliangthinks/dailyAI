import os
import requests
import logging
from .base_news_adapter import BaseNewsAdapter
from datetime import datetime, timedelta # Re-added for date calculation

class GNewsAdapter(BaseNewsAdapter):
    """Adapter for fetching news candidates from the GNews API."""

    BASE_URL = "https://gnews.io/api/v4/search"

    def fetch_candidates(self, config: dict, source_config: dict) -> list[dict]:
        """Fetches news articles from GNews based on the provided config.

        Args:
            config: The main application configuration dictionary.
            source_config: Dictionary containing specific configuration for this source
                           (enabled flag, specific limits if needed).

        Returns:
            A list of dictionaries, each representing a candidate article
            with keys 'title', 'url', and 'source'. Returns an empty list on error.
        """
        api_key = os.environ.get("GNEWS_API_KEY")
        if not api_key:
            logging.error("GNEWS_API_KEY environment variable not set. Cannot fetch from GNews.")
            return []

        # Get global query and days_ago from main config
        query = config.get('gnews_query')
        days_ago = config.get('gnews_days_ago', 7) # Default to 7 if not set
        max_results = source_config.get('max_results', 10) # Use limit calculated in main

        if not query:
            logging.error("Main configuration missing 'gnews_query'. Cannot fetch.")
            return []

        # Get optional params from source_config if needed (like lang, country)
        lang = source_config.get('lang', 'en') # Default to English
        country = source_config.get('country')
        sortby = source_config.get('sortby', 'publishedAt') # Allow override via source_config
        
        # Calculate 'from' date based on config
        try:
            from_datetime = datetime.utcnow() - timedelta(days=int(days_ago))
            from_param = from_datetime.strftime('%Y-%m-%dT%H:%M:%SZ')
        except ValueError:
            logging.error(f"Invalid value for gnews_days_ago in config: '{days_ago}'. Must be an integer. Using default 7.")
            from_datetime = datetime.utcnow() - timedelta(days=7)
            from_param = from_datetime.strftime('%Y-%m-%dT%H:%M:%SZ')

        params = {
            'q': query,
            'max': max_results,
            'lang': lang,
            'sortby': sortby,
            'from': from_param, # Use calculated 'from' parameter
            'apikey': api_key
        }
        if country:
             params['country'] = country

        try:
            logging.info(f"Fetching GNews with query: '{query}', max: {max_results}, lang: {lang}")
            response = requests.get(self.BASE_URL, params=params, timeout=15) # Added timeout
            response.raise_for_status() # Raise HTTPError for bad responses (4xx or 5xx)

            data = response.json()
            articles = data.get('articles', [])

            candidates = []
            for article in articles:
                candidates.append({
                    'title': article.get('title'),
                    'url': article.get('url'),
                    'source': article.get('source', {}).get('name', 'GNews') # Use source name if available
                    # Optionally add description: article.get('description')
                    # Optionally add publishedAt: article.get('publishedAt')
                })
            
            logging.info(f"Successfully fetched {len(candidates)} articles from GNews.")
            return candidates

        except requests.exceptions.RequestException as e:
            logging.error(f"Error fetching data from GNews API: {e}", exc_info=True)
            return []
        except Exception as e:
            logging.error(f"An unexpected error occurred during GNews fetching: {e}", exc_info=True)
            return [] 