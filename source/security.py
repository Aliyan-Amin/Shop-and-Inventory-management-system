"""Small security helpers kept out of the routes so they can be tested alone."""
import hmac
import time


def same_token(a, b):
    """Constant-time comparison for CSRF tokens."""
    return bool(a) and bool(b) and hmac.compare_digest(str(a), str(b))


class LoginThrottle:
    """Block a username for `lock_seconds` after `limit` wrong passwords (in memory, per process)."""

    def __init__(self, limit=5, lock_seconds=60, clock=time.monotonic):
        self.limit, self.lock_seconds, self.clock = limit, lock_seconds, clock
        self._fails = {}  # username -> (count, locked_until)

    def blocked(self, username):
        count, until = self._fails.get(username, (0, 0))
        return count >= self.limit and self.clock() < until

    def failed(self, username):
        count, until = self._fails.get(username, (0, 0))
        if count >= self.limit and self.clock() >= until:
            count = 0  # lock expired: start counting again
        count += 1
        self._fails[username] = (count, self.clock() + self.lock_seconds)

    def succeeded(self, username):
        self._fails.pop(username, None)
