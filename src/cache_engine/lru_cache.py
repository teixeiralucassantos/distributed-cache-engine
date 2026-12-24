"""Cache LRU (least recently used) com get/put O(1), via lista duplamente
ligada + dicionario -- a implementacao classica, sem usar OrderedDict
para deixar explicito o mecanismo de evicao.
"""
from __future__ import annotations

from typing import Any


class _Node:
    __slots__ = ("key", "value", "prev", "next")

    def __init__(self, key: Any = None, value: Any = None):
        self.key = key
        self.value = value
        self.prev: _Node | None = None
        self.next: _Node | None = None


class LRUCache:
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("capacity deve ser positiva")
        self.capacity = capacity
        self._nodes: dict[Any, _Node] = {}
        self._head = _Node()  # sentinela: head.next = mais recente
        self._tail = _Node()  # sentinela: tail.prev = menos recente
        self._head.next = self._tail
        self._tail.prev = self._head
        self.evicted_keys: list[Any] = []

    def __len__(self) -> int:
        return len(self._nodes)

    def __contains__(self, key: Any) -> bool:
        return key in self._nodes

    def get(self, key: Any) -> Any:
        node = self._nodes.get(key)
        if node is None:
            raise KeyError(key)
        self._move_to_front(node)
        return node.value

    def put(self, key: Any, value: Any) -> None:
        existing = self._nodes.get(key)
        if existing is not None:
            existing.value = value
            self._move_to_front(existing)
            return

        node = _Node(key, value)
        self._nodes[key] = node
        self._insert_at_front(node)

        if len(self._nodes) > self.capacity:
            self._evict_least_recently_used()

    def _insert_at_front(self, node: _Node) -> None:
        node.next = self._head.next
        node.prev = self._head
        self._head.next.prev = node
        self._head.next = node

    def _remove(self, node: _Node) -> None:
        node.prev.next = node.next
        node.next.prev = node.prev

    def _move_to_front(self, node: _Node) -> None:
        self._remove(node)
        self._insert_at_front(node)

    def _evict_least_recently_used(self) -> None:
        lru_node = self._tail.prev
        self._remove(lru_node)
        del self._nodes[lru_node.key]
        self.evicted_keys.append(lru_node.key)
