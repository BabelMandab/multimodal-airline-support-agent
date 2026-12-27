"""Thread-safe fixed-window IP rate limiter for a single-process demo."""
from threading import Lock
from time import monotonic


class FixedWindowRateLimiter:
    def __init__(self, limit: int = 60, window_seconds: int = 60):
        self.limit = max(1, limit)
        self.window_seconds = max(1, window_seconds)
        self._windows: dict[str, tuple[float, int]] = {}
        self._lock = Lock()

    def allow(self, key: str, now: float | None = None) -> bool:
        current = monotonic() if now is None else now
        with self._lock:
            started, count = self._windows.get(key, (current, 0))
            if current - started >= self.window_seconds:
                started, count = current, 0
            if count >= self.limit:
                self._windows[key] = (started, count)
                return False
            self._windows[key] = (started, count + 1)
            if len(self._windows) > 10_000:
                cutoff = current - self.window_seconds
                self._windows = {k: v for k, v in self._windows.items() if v[0] >= cutoff}
            return True
