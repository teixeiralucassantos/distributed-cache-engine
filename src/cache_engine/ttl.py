"""Expiracao por tempo de vida (TTL), com relogio injetavel para que os
testes de expiracao rodem instantaneamente, sem dormir de verdade.
"""
from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class TTLEntry:
    value: Any
    expires_at: float | None  # None = nunca expira


class TTLStore:
    def __init__(self, clock: Callable[[], float] = time.monotonic):
        self._clock = clock
        self._entries: dict[Any, TTLEntry] = {}

    def set(self, key: Any, value: Any, ttl_seconds: float | None = None) -> None:
        expires_at = self._clock() + ttl_seconds if ttl_seconds is not None else None
        self._entries[key] = TTLEntry(value, expires_at)

    def get(self, key: Any) -> Any:
        entry = self._entries.get(key)
        if entry is None:
            raise KeyError(key)
        if entry.expires_at is not None and self._clock() >= entry.expires_at:
            del self._entries[key]
            raise KeyError(key)
        return entry.value

    def __contains__(self, key: Any) -> bool:
        try:
            self.get(key)
            return True
        except KeyError:
            return False

    def purge_expired(self) -> list[Any]:
        now = self._clock()
        expired = [k for k, e in self._entries.items() if e.expires_at is not None and now >= e.expires_at]
        for key in expired:
            del self._entries[key]
        return expired
