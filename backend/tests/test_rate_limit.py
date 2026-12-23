from app.core.rate_limit import SlidingWindowRateLimiter


def test_sliding_window_rate_limiter_enforces_and_resets():
    limiter = SlidingWindowRateLimiter(max_requests=2, window_seconds=10)
    assert limiter.check("ip1", now=0.0) == (True, 0)
    assert limiter.check("ip1", now=1.0) == (True, 0)
    allowed, retry = limiter.check("ip1", now=2.0)
    assert allowed is False
    assert retry >= 1
    assert limiter.check("ip1", now=11.0) == (True, 0)
    assert limiter.check("ip2", now=2.0) == (True, 0)
