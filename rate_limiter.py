"""Minimal in-memory, per-IP rate limiting.

Two limits:
  1. At most MAX_REQUESTS_PER_WINDOW requests per IP per WINDOW_SECONDS.
  2. At most 1 active request per IP at a time.

State lives in memory, so it resets when the app restarts.
"""

import threading
import time
from collections import deque
from contextlib import contextmanager

MAX_REQUESTS_PER_WINDOW = 5
WINDOW_SECONDS = 60 * 60  # 1 hour


class RateLimitError(Exception):
    """Raised when a user exceeds a limit. The message is shown to the user."""


_lock = threading.Lock()
_request_times = {}  # ip -> deque of request timestamps within the window
_active_ips = set()  # ips with a request currently running


def _prune(now):
    """Drop timestamps older than the window and forget IPs with none left."""
    cutoff = now - WINDOW_SECONDS
    for ip in list(_request_times):
        times = _request_times[ip]
        while times and times[0] <= cutoff:
            times.popleft()
        if not times:
            del _request_times[ip]


@contextmanager
def rate_limit(ip):
    """Reserve a request slot for `ip`, or raise RateLimitError."""
    now = time.monotonic()

    with _lock:
        _prune(now)

        if ip in _active_ips:
            raise RateLimitError(
                "⏳ You already have a summary in progress. "
                "Please wait for it to finish before starting another."
            )

        times = _request_times.get(ip, deque())
        if len(times) >= MAX_REQUESTS_PER_WINDOW:
            wait_minutes = int((times[0] + WINDOW_SECONDS - now) // 60) + 1
            raise RateLimitError(
                f"🚦 You've reached the limit of {MAX_REQUESTS_PER_WINDOW} "
                f"summaries per hour. Please try again in about "
                f"{wait_minutes} minute(s)."
            )

        times.append(now)
        _request_times[ip] = times
        _active_ips.add(ip)

    try:
        yield
    finally:
        # Always release the active slot, even if summarization fails.
        with _lock:
            _active_ips.discard(ip)
