"""Combina a politica de evicao (LRU ou LFU) com TTL opcional por chave e
coleta de metricas, numa interface unica -- o cache que uma aplicacao de
verdade usaria.
"""
from __future__ import annotations

import time
from typing import Any, Callable, Literal

from .lfu_cache import LFUCache
from .lru_cache import LRUCache
from .stats import CacheStats
from .ttl import TTLStore

EvictionPolicy = Literal["lru", "lfu"]


class _Missing:
    pass


_MISSING = _Missing()


class CacheStore:
    def __init__(
        self,
        capacity: int,
        policy: EvictionPolicy = "lru",
        clock: Callable[[], float] = time.monotonic,
    ):
        self._policy_name = policy
        self._policy = LRUCache(capacity) if policy == "lru" else LFUCache(capacity)
        self._ttl = TTLStore(clock=clock)
        self.stats = CacheStats()

    def set(self, key: Any, value: Any, ttl_seconds: float | None = None) -> None:
        self._policy.put(key, value)
        self._ttl.set(key, value, ttl_seconds)
        self._sync_evictions()

    def get(self, key: Any, default: Any = _MISSING) -> Any:
        try:
            value = self._ttl.get(key)
        except KeyError:
            self.stats.record_miss()
            if default is _MISSING:
                raise
            return default
        # mantem a politica de evicao sincronizada (conta como acesso).
        try:
            self._policy.get(key)
        except KeyError:
            pass
        self.stats.record_hit()
        return value

    def __contains__(self, key: Any) -> bool:
        return key in self._ttl

    def __len__(self) -> int:
        return len(self._policy)

    def _sync_evictions(self) -> None:
        evicted = getattr(self._policy, "evicted_keys", [])
        if evicted:
            self.stats.record_eviction(len(evicted))
            for key in evicted:
                self._ttl._entries.pop(key, None)
            self._policy.evicted_keys = []
