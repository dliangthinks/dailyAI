# This file makes 'adapters' a Python package

# Optionally import base classes or specific adapters for easier access
from .base_news_adapter import BaseNewsAdapter
from .base_tts_adapter import BaseTTSAdapter
from .base_summarizer_adapter import BaseSummarizerAdapter
from .base_storage_adapter import BaseStorageAdapter

# Import concrete implementations
from .openai_tts_adapter import OpenAITTSAdapter
from .local_storage_adapter import LocalStorageAdapter
from .gnews_adapter import GNewsAdapter
# Add other implemented adapters here as they are created, e.g.:
from .openai_summarizer_adapter import OpenAISummarizerAdapter
from .deepinfra_tts_adapter import DeepInfraTTSAdapter
# from .arxiv_adapter import ArxivAdapter
# ... etc. 

__all__ = [
    'BaseNewsAdapter',
    'BaseSummarizerAdapter',
    'BaseTTSAdapter',
    'BaseStorageAdapter',
    'GNewsAdapter',
    'OpenAISummarizerAdapter',
    'OpenAITTSAdapter',
    'DeepInfraTTSAdapter',
    'LocalStorageAdapter',
] 