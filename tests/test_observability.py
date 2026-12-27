from app.observability import RequestMetrics


def test_metrics_track_status_latency_and_paths():
    metrics = RequestMetrics()
    metrics.record("/api/chat", 200, 20.0)
    metrics.record("/api/chat", 429, 10.0)
    metrics.record("/api/chat", 503, 30.0)
    snapshot = metrics.snapshot()
    assert snapshot["requests_total"] == 3
    assert snapshot["failures_total"] == 1
    assert snapshot["rate_limited_total"] == 1
    assert snapshot["average_latency_ms"] == 20.0
    assert snapshot["requests_by_path"]["/api/chat"] == 3
