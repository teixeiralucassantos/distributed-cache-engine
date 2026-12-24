import pytest

from cache_engine.lru_cache import LRUCache


def test_put_and_get():
    cache = LRUCache(capacity=2)
    cache.put("a", 1)
    assert cache.get("a") == 1


def test_get_missing_key_raises():
    cache = LRUCache(capacity=2)
    with pytest.raises(KeyError):
        cache.get("nao-existe")


def test_eviction_removes_least_recently_used():
    cache = LRUCache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("c", 3)  # deve evictar "a" (menos recentemente usada)
    assert "a" not in cache
    assert "b" in cache
    assert "c" in cache
    assert cache.evicted_keys == ["a"]


def test_get_refreshes_recency():
    cache = LRUCache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")  # agora "a" e mais recente que "b"
    cache.put("c", 3)  # deve evictar "b", nao "a"
    assert "a" in cache
    assert "b" not in cache


def test_put_existing_key_updates_value_and_recency():
    cache = LRUCache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.put("a", 99)  # atualiza e torna "a" mais recente
    cache.put("c", 3)  # deve evictar "b"
    assert cache.get("a") == 99
    assert "b" not in cache


def test_capacity_must_be_positive():
    with pytest.raises(ValueError):
        LRUCache(capacity=0)


def test_len_reflects_current_size():
    cache = LRUCache(capacity=5)
    cache.put("a", 1)
    cache.put("b", 2)
    assert len(cache) == 2
