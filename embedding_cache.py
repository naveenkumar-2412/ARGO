import os
import json
import hashlib
from typing import List, Optional, Union
import numpy as np

class EmbeddingCache:
    def __init__(self, cache_dir: str = "embedding_cache"):
        self.cache_dir = cache_dir
        if not os.path.exists(cache_dir):
            os.makedirs(cache_dir)
            
    def _get_cache_path(self, text: str) -> str:
        """Get the cache file path for a given text."""
        # Create a hash of the text to use as filename
        text_hash = hashlib.md5(text.encode()).hexdigest()
        return os.path.join(self.cache_dir, f"{text_hash}.json")
    
    def get_cached_embedding(self, text: str) -> Optional[List[float]]:
        """Retrieve cached embedding if it exists."""
        cache_path = self._get_cache_path(text)
        if os.path.exists(cache_path):
            try:
                with open(cache_path, 'r') as f:
                    return json.load(f)
            except:
                return None
        return None
    
    def cache_embedding(self, text: str, embedding: List[float]):
        """Cache an embedding for future use."""
        cache_path = self._get_cache_path(text)
        with open(cache_path, 'w') as f:
            json.dump(embedding, f)