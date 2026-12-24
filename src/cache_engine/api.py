"""API REST (FastAPI) do cache -- get/set/delete via HTTP, simulando um
servico de cache remoto."""
from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .cache_store import CacheStore

app = FastAPI(title="Distributed Cache Engine", version="1.0.0")

_capacity = int(os.environ.get("CACHE_CAPACITY", "1000"))
_policy = os.environ.get("CACHE_POLICY", "lru")
_store = CacheStore(capacity=_capacity, policy=_policy)


class SetRequest(BaseModel):
    value: object
    ttl_seconds: float | None = None


@app.put("/cache/{key}")
def set_key(key: str, payload: SetRequest) -> dict[str, str]:
    _store.set(key, payload.value, payload.ttl_seconds)
    return {"status": "ok"}


@app.get("/cache/{key}")
def get_key(key: str) -> dict:
    try:
        value = _store.get(key)
    except KeyError:
        raise HTTPException(status_code=404, detail="chave nao encontrada ou expirada")
    return {"key": key, "value": value}


@app.get("/stats")
def get_stats() -> dict:
    return {
        "hits": _store.stats.hits,
        "misses": _store.stats.misses,
        "evictions": _store.stats.evictions,
        "hit_rate": _store.stats.hit_rate,
        "size": len(_store),
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
