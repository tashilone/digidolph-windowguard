"""Process-local rolling admission control. No requests or credentials."""
from collections import deque
from math import isfinite
from threading import Lock
from time import monotonic


def _seconds(value):
    if type(value) not in (int, float) or not isfinite(value) or value <= 0:
        raise ValueError("expected a positive finite duration")
    return value


class Window:
    """One quota shared by threads. A zero delay means a permit was consumed."""

    def __init__(self, limit, seconds, *, clock=monotonic):
        if type(limit) is not int or limit < 1:
            raise ValueError("expected a positive integer limit")
        self._limit = limit
        self._seconds = _seconds(seconds)
        self._clock = clock
        self._times = deque()
        self._lock = Lock()
        self._until = float("-inf")

    def defer(self, seconds):
        """Extend a provider cooldown without shortening a longer one."""
        delay = _seconds(seconds)
        with self._lock:
            self._until = max(self._until, self._clock() + delay)

    def reserve(self):
        """Reserve now or return seconds until a retry might succeed."""
        with self._lock:
            now = self._clock()
            while self._times and now >= self._times[0] + self._seconds:
                self._times.popleft()
            ready = self._until
            if len(self._times) >= self._limit:
                ready = max(ready, self._times[0] + self._seconds)
            if ready > now:
                return ready - now
            self._times.append(now)
            return 0.0
