import pytest

from cache_engine.cache_store import CacheStore


def test_set_and_get_with_lru_policy():
    store = CacheStore(capacity=2, policy="lru")
    store.set("a", 1)
    assert store.get("a") == 1
    assert store.stats.hits == 1


def test_get_missing_key_records_miss_and_raises():
    store = CacheStore(capacity=2, policy="lru")
    with pytest.raises(KeyError):
        store.get("nao-existe")
    assert store.stats.misses == 1


def test_get_with_default_returns_default_on_miss():
    store = CacheStore(capacity=2, policy="lru")
    assert store.get("nao-existe", default="fallback") == "fallback"


def test_eviction_updates_stats():
    store = CacheStore(capacity=1, policy="lru")
    store.set("a", 1)
    store.set("b", 2)  # evicta "a"
    assert store.stats.evictions == 1
    assert "a" not in store


def test_lfu_policy_evicts_least_frequently_used():
    store = CacheStore(capacity=2, policy="lfu")
    store.set("a", 1)
    store.set("b", 2)
    store.get("a")
    store.set("c", 3)
    assert "b" not in store
    assert "a" in store


def test_ttl_expiration_with_injected_clock():
    times = iter([0.0, 10.0])
    store = CacheStore(capacity=5, policy="lru", clock=lambda: next(times))
    store.set("a", 1, ttl_seconds=2.0)
    with pytest.raises(KeyError):
        store.get("a")


def test_hit_rate_computed_correctly():
    store = CacheStore(capacity=5, policy="lru")
    store.set("a", 1)
    store.get("a")
    store.get("a")
    with pytest.raises(KeyError):
        store.get("b")
    assert store.stats.hit_rate == 2 / 3
