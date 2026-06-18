"""
ingestion/firewall.py
----------------------
Pre-Ingestion Deduplication Firewall.

Algorithm
─────────
1. Receive a structured log dict
2. Compute fingerprint = SHA-256(service + level + message)
3. Check Redis key  dedup:{fingerprint}
4a. Key EXISTS  → increment occurrence counter, return DROPPED
4b. Key MISSING → SET key with TTL=DEDUP_TTL_SECONDS, return PASS

This means an identical (service, level, message) combination seen
within the TTL window is deduplicated. Only the first occurrence is
forwarded to the Redis Stream. Subsequent hits increment the counter
so the downstream alert system knows how many times it occurred.

Redis Key Schema
────────────────
  dedup:{fingerprint}          → occurrence count (int, TTL=60s)

The fingerprint does NOT include timestamp or trace_id intentionally —
those change per log line even for identical messages.
"""

import hashlib
from typing import Literal

import redis as redis_lib

from shared.config import DEDUP_TTL_SECONDS
from shared.logger import get_logger

log = get_logger("ingestion.firewall")

FirewallResult = Literal["PASS", "DROPPED"]


class DeduplicationFirewall:
    """
    Stateful dedup firewall backed by Redis.

    Args:
        redis_client : An open redis.Redis connection (decode_responses=True).
    """

    def __init__(self, redis_client: redis_lib.Redis) -> None:
        self._r = redis_client

    # ──────────────────────────────────────────
    # Public API
    # ──────────────────────────────────────────

    def check(self, log_entry: dict) -> FirewallResult:
        """
        Evaluate a log entry against the dedup window.

        Returns
        ───────
        "PASS"    → first occurrence, caller should forward to Redis Stream
        "DROPPED" → duplicate within TTL window, caller should discard
        """
        fingerprint = self._fingerprint(log_entry)
        redis_key = f"dedup:{fingerprint}"

        # Atomic: INCR returns new value; if key didn't exist it starts at 1
        count = self._r.incr(redis_key)

        if count == 1:
            # First occurrence — set TTL
            self._r.expire(redis_key, DEDUP_TTL_SECONDS)
            log.debug(
                f"PASS  | fingerprint={fingerprint[:12]}… "
                f"service={log_entry.get('service')} "
                f"level={log_entry.get('level')}"
            )
            return "PASS"

        # Duplicate — TTL is already set; just log and drop
        log.debug(
            f"DROP  | fingerprint={fingerprint[:12]}… "
            f"occurrence=#{count} "
            f"service={log_entry.get('service')} "
            f"msg={log_entry.get('message', '')[:60]}"
        )
        return "DROPPED"

    def get_occurrence_count(self, log_entry: dict) -> int:
        """Return how many times this log fingerprint was seen in the current window."""
        fingerprint = self._fingerprint(log_entry)
        redis_key = f"dedup:{fingerprint}"
        value = self._r.get(redis_key)
        return int(value) if value else 0

    # ──────────────────────────────────────────
    # Private helpers
    # ──────────────────────────────────────────

    @staticmethod
    def _fingerprint(log_entry: dict) -> str:
        """
        Deterministic fingerprint from the stable identity fields of a log.

        Uses SHA-256 over (service + level + message) concatenated with
        a separator to prevent accidental collisions.
        """
        raw = "|".join([
            log_entry.get("service", ""),
            log_entry.get("level", ""),
            log_entry.get("message", ""),
        ])
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()
