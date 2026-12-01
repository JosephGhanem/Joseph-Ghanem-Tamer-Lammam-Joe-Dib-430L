import logging
from collections import OrderedDict
from threading import Lock
from time import monotonic

from fastapi import HTTPException

logger = logging.getLogger('uvicorn.error').getChild(__name__)


class Circuit:
    """Independent failure budget for one upstream endpoint."""

    def __init__(self, failures, cooldown, clock=monotonic):
        self.failures = failures
        self.cooldown = cooldown
        self.clock = clock
        self.lock = Lock()
        self.failure_count = 0
        self.reopen_at = None
        self.probing = False
        self.epoch = 0

    def begin(self):
        with self.lock:
            if self.reopen_at is not None:
                if self.probing or self.clock() < self.reopen_at:
                    raise HTTPException(503, 'Report source circuit is open',
                                        headers={'Retry-After': str(self.cooldown)})
                self.probing = True
                logger.info('Report source circuit half-open')
            return self.epoch

    def complete(self, epoch, available):
        with self.lock:
            if epoch != self.epoch:
                return
            if available:
                self.failure_count = 0
                if self.probing:
                    self.epoch += 1
                    logger.info('Report source circuit closed')
                self.probing = False
                self.reopen_at = None
                return
            self.failure_count += 1
            if self.probing or self.failure_count >= self.failures:
                self.epoch += 1
                self.probing = False
                self.reopen_at = self.clock() + self.cooldown
                logger.warning('Report source circuit opened')


class ReportCache:
    """Bounded per-process cache. A database revision is part of every key."""

    def __init__(self, ttl, capacity=128, clock=monotonic):
        self.ttl = ttl
        self.capacity = capacity
        self.clock = clock
        self.lock = Lock()
        self.entries = OrderedDict()

    def get(self, key):
        with self.lock:
            entry = self.entries.pop(key, None)
            if entry is None or entry[0] <= self.clock():
                return None
            self.entries[key] = entry
            return entry[1]

    def put(self, key, value):
        with self.lock:
            self.entries[key] = (self.clock() + self.ttl, value)
            self.entries.move_to_end(key)
            if len(self.entries) > self.capacity:
                self.entries.popitem(last=False)
