from __future__ import annotations
from pydantic import BaseModel
from typing import List

class MemoryItem(BaseModel):
    id: str
    content: str
    salience: float = 0.5
    kind: str = "ephemeral"  # ephemeral|short|long

class MemoryStore:
    def __init__(self):
        self._items: List[MemoryItem] = []

    def add(self, item: MemoryItem):
        self._items.append(item)

    def top(self, n: int = 5) -> List[MemoryItem]:
        return sorted(self._items, key=lambda x: x.salience, reverse=True)[:n]

    def summarize(self) -> str:
        parts = [m.content for m in self.top(6)]
        return " | ".join(parts)[:800]

memory_store = MemoryStore()

__all__ = ["MemoryItem", "MemoryStore", "memory_store"]
