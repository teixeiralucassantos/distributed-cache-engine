import pytest

from cache_engine.lfu_cache import LFUCache


def test_put_and_get():
    cache = LFUCache(capacity=2)
    cache.put("a", 1)
    assert cache.get("a") == 1


def test_eviction_removes_least_frequently_used():
    cache = LFUCache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")  # frequencia de "a" = 2, "b" continua em 1
    cache.put("c", 3)  # deve evictar "b" (menor frequencia)
    assert "b" not in cache
    assert "a" in cache
    assert "c" in cache


def test_tie_breaks_by_least_recently_used_within_same_frequency():
    cache = LFUCache(capacity=2)
    cache.put("a", 1)
    cache.put("b", 2)
    # "a" e "b" tem frequencia 1; "a" foi inserido primeiro, entao e o
    # candidato a evicao em caso de empate de frequencia.
    cache.put("c", 3)
    assert "a" not in cache
    assert "b" in cache


def test_get_missing_key_raises():
    cache = LFUCache(capacity=2)
    with pytest.raises(KeyError):
        cache.get("nao-existe")


def test_put_existing_key_increments_frequency():
    cache = LFUCache(capacity=2)
    cache.put("a", 1)
    cache.put("a", 2)  # atualiza valor e aumenta frequencia
    cache.put("b", 3)
    cache.put("c", 4)  # deve evictar "b" (frequencia 1), nao "a" (frequencia 2)
    assert "a" in cache
    assert "b" not in cache
    assert cache.get("a") == 2


def test_capacity_must_be_positive():
    with pytest.raises(ValueError):
        LFUCache(capacity=0)
