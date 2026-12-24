"""Motor de cache em memoria com politicas de evicao LRU/LFU, TTL e metricas."""

from .cache_store import CacheStore
from .lfu_cache import LFUCache
from .lru_cache import LRUCache
from .stats import CacheStats
from .ttl import TTLStore

__all__ = ["CacheStore", "LFUCache", "LRUCache", "CacheStats", "TTLStore"]
