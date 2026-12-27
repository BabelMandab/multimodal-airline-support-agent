"""In-process request metrics. Exported as JSON for local inspection."""
from collections import Counter
from threading import Lock


class RequestMetrics:
    def __init__(self):
        self._lock = Lock()
        self._requests = 0
        self._rate_limited = 0
        self._failures = 0
        self._latency_ms_total = 0.0
        self._by_status: Counter[str] = Counter()
        self._by_path: Counter[str] = Counter()

    def record(self, path: str, status_code: int, latency_ms: float) -> None:
        with self._lock:
            self._requests += 1
            self._latency_ms_total += max(0.0, latency_ms)
            self._by_status[str(status_code)] += 1
            self._by_path[path] += 1
            if status_code == 429:
                self._rate_limited += 1
            if status_code >= 500:
                self._failures += 1

    def snapshot(self) -> dict:
        with self._lock:
            return {
                "requests_total": self._requests,
                "failures_total": self._failures,
                "rate_limited_total": self._rate_limited,
                "average_latency_ms": round(self._latency_ms_total / self._requests, 2) if self._requests else 0.0,
                "responses_by_status": dict(self._by_status),
                "requests_by_path": dict(self._by_path),
                "note": "In-memory process metrics; reset when the app restarts.",
            }


request_metrics = RequestMetrics()
