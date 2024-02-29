import time
from dataclasses import dataclass
from typing import Optional
from ..models import EpochSnapshot


@dataclass
class _Entry:
    snapshot: EpochSnapshot
    expires_at: float


class EpochSnapshotCache:
    def __init__(self, ttl_seconds: float = 60.0) -> None:
        self._ttl = ttl_seconds
        self._store: dict[str, _Entry] = {}

    def set(self, key: str, snapshot: EpochSnapshot) -> None:
        self._store[key] = _Entry(snapshot=snapshot, expires_at=time.monotonic() + self._ttl)

    def get(self, key: str) -> Optional[EpochSnapshot]:
        entry = self._store.get(key)
        if entry is None:
            return None
        if time.monotonic() > entry.expires_at:
            del self._store[key]
            return None
        return entry.snapshot

    def invalidate(self, key: str) -> None:
        self._store.pop(key, None)

    def clear(self) -> None:
        self._store.clear()

    def size(self) -> int:
        now = time.monotonic()
        return sum(1 for e in self._store.values() if e.expires_at > now)

    def keys(self) -> list[str]:
        now = time.monotonic()
        return [k for k, e in self._store.items() if e.expires_at > now]
