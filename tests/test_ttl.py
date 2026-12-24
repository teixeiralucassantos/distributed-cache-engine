import pytest

from cache_engine.ttl import TTLStore


def test_entry_without_ttl_never_expires():
    clock = iter([0.0, 1000.0])
    store = TTLStore(clock=lambda: next(clock))
    store.set("a", 1)
    assert store.get("a") == 1


def test_entry_expires_after_ttl():
    times = iter([0.0, 0.0, 5.0])  # set, get(antes), get(depois de expirar)
    store = TTLStore(clock=lambda: next(times))
    store.set("a", 1, ttl_seconds=2.0)
    assert store.get("a") == 1
    with pytest.raises(KeyError):
        store.get("a")


def test_contains_reflects_expiration():
    times = iter([0.0, 5.0])
    store = TTLStore(clock=lambda: next(times))
    store.set("a", 1, ttl_seconds=2.0)
    assert ("a" in store) is False


def test_purge_expired_removes_only_expired_entries():
    times = iter([0.0, 0.0, 10.0])  # set a, set b, purge
    store = TTLStore(clock=lambda: next(times))
    store.set("a", 1, ttl_seconds=2.0)
    store.set("b", 2, ttl_seconds=100.0)
    expired = store.purge_expired()
    assert expired == ["a"]
    assert "a" not in store._entries
    assert "b" in store._entries
