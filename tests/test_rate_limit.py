from app.rate_limit import FixedWindowRateLimiter


def test_fixed_window_allows_limit_then_blocks_until_window_resets():
    limiter = FixedWindowRateLimiter(limit=2, window_seconds=10)
    assert limiter.allow("client-a", now=0)
    assert limiter.allow("client-a", now=1)
    assert not limiter.allow("client-a", now=2)
    assert limiter.allow("client-a", now=10)


def test_rate_limits_are_isolated_by_key():
    limiter = FixedWindowRateLimiter(limit=1, window_seconds=10)
    assert limiter.allow("client-a", now=0)
    assert not limiter.allow("client-a", now=1)
    assert limiter.allow("client-b", now=1)
