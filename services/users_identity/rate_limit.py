from collections import OrderedDict
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import HTTPException, Request

from shared.config import settings


class AuthenticationLimiter:
    def __init__(self, clock=monotonic):
        self.clock = clock
        self.buckets = OrderedDict()
        self.lock = Lock()

    def consume(self, key, limit, window):
        with self.lock:
            now = self.clock()
            while self.buckets:
                first = next(iter(self.buckets))
                if self.buckets[first][0] > now:
                    break
                self.buckets.popitem(last=False)
            if key not in self.buckets and len(self.buckets) >= 10_000:
                return ceil(self.buckets[next(iter(self.buckets))][0] - now)
            expiry, used = self.buckets.get(key, (now + window, 0))
            if used >= limit:
                return ceil(expiry - now)
            self.buckets[key] = (expiry, used + 1)
            return None


limiter = AuthenticationLimiter()


def limit_authentication(request: Request):
    config = settings()
    host = request.client.host if request.client else 'unknown'
    route = request.scope['route'].path
    retry = limiter.consume((host, route), config.auth_rate_limit, config.auth_rate_window_seconds)
    if retry is not None:
        raise HTTPException(429, 'Authentication rate limit exceeded', headers={'Retry-After': str(retry)})
