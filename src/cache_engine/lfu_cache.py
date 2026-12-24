"""Cache LFU (least frequently used) com get/put O(1), via baldes de
frequencia -- cada frequencia mantem um conjunto ordenado de chaves (um
dict usado como conjunto ordenado por insercao), e desempate por
LRU dentro da mesma frequencia.
"""
from __future__ import annotations

from typing import Any


class LFUCache:
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("capacity deve ser positiva")
        self.capacity = capacity
        self._values: dict[Any, Any] = {}
        self._frequencies: dict[Any, int] = {}
        self._buckets: dict[int, dict[Any, None]] = {}  # dict como conjunto ordenado
        self._min_frequency = 0
        self.evicted_keys: list[Any] = []

    def __len__(self) -> int:
        return len(self._values)

    def __contains__(self, key: Any) -> bool:
        return key in self._values

    def get(self, key: Any) -> Any:
        if key not in self._values:
            raise KeyError(key)
        self._bump_frequency(key)
        return self._values[key]

    def put(self, key: Any, value: Any) -> None:
        if key in self._values:
            self._values[key] = value
            self._bump_frequency(key)
            return

        if len(self._values) >= self.capacity:
            self._evict_least_frequently_used()

        self._values[key] = value
        self._frequencies[key] = 1
        self._buckets.setdefault(1, {})[key] = None
        self._min_frequency = 1

    def _bump_frequency(self, key: Any) -> None:
        freq = self._frequencies[key]
        del self._buckets[freq][key]
        if not self._buckets[freq] and freq == self._min_frequency:
            self._min_frequency += 1
        new_freq = freq + 1
        self._frequencies[key] = new_freq
        self._buckets.setdefault(new_freq, {})[key] = None

    def _evict_least_frequently_used(self) -> None:
        bucket = self._buckets[self._min_frequency]
        # A primeira chave inserida no balde e a menos recentemente usada
        # entre as de menor frequencia (desempate LRU).
        key_to_evict = next(iter(bucket))
        del bucket[key_to_evict]
        del self._values[key_to_evict]
        del self._frequencies[key_to_evict]
        self.evicted_keys.append(key_to_evict)
