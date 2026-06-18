"""
tests/test_dedup.py
--------------------
Deduplication Firewall Verification Script

Proves that the firewall works correctly:
  1. Send the SAME log entry 10 times rapidly
  2. Assert XLEN logs:raw == 1 (not 10)
  3. Assert dedup counter == 10 (key incremented, not duplicated)

Usage:
    # Make sure Redis is running first:
    docker run -p 6379:6379 redis:7-alpine

    # Run the test:
    python tests/test_dedup.py

    # Or against a specific Redis URL:
    REDIS_URL=redis://localhost:6379/0 python tests/test_dedup.py
"""

import os
import sys
import time

# Allow running from repo root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import redis as redis_lib

from ingestion.firewall import DeduplicationFirewall
from ingestion.stream_writer import StreamWriter
from shared.config import REDIS_URL, STREAM_RAW_LOGS

# ──────────────────────────────────────────────────────────────
# ANSI colours for readable output
# ──────────────────────────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
RESET  = "\033[0m"
BOLD   = "\033[1m"

def ok(msg):  print(f"  {GREEN}✅ PASS{RESET}  {msg}")
def fail(msg): print(f"  {RED}❌ FAIL{RESET}  {msg}"); sys.exit(1)
def info(msg): print(f"  {CYAN}ℹ {RESET} {msg}")
def head(msg): print(f"\n{BOLD}{YELLOW}{msg}{RESET}")


# ──────────────────────────────────────────────────────────────
# Fixtures
# ──────────────────────────────────────────────────────────────

IDENTICAL_LOG = {
    "timestamp":  "2026-06-18T06:00:00.000000Z",
    "trace_id":   "test-trace-0000",          # same every time (intentional)
    "service":    "user-service",
    "level":      "ERROR",
    "message":    "DB connection timeout after 30s",
    "host":       "server-3",
    "version":    "1.5.0",
    "endpoint":   "/api/users",
    "latency_ms": "5000",
}

UNIQUE_LOG_A = {**IDENTICAL_LOG, "message": "Unique log A — should always PASS"}
UNIQUE_LOG_B = {**IDENTICAL_LOG, "message": "Unique log B — should always PASS"}


# ──────────────────────────────────────────────────────────────
# Test runner
# ──────────────────────────────────────────────────────────────

def run_tests():
    head("=" * 60)
    head("  Deduplication Firewall — Verification Suite")
    head("=" * 60)

    # Connect to Redis
    info(f"Connecting to Redis at {REDIS_URL} ...")
    try:
        r = redis_lib.from_url(REDIS_URL, decode_responses=True)
        r.ping()
        ok("Redis connection established")
    except redis_lib.ConnectionError as exc:
        fail(f"Cannot connect to Redis: {exc}\n  → Is Redis running? (docker run -p 6379:6379 redis:7-alpine)")

    firewall = DeduplicationFirewall(r)
    writer   = StreamWriter(r)

    # ── Clean slate ─────────────────────────────────────────
    head("Test 0 — Clean slate")
    # Delete stream + any leftover dedup keys
    r.delete(STREAM_RAW_LOGS)
    # Clear any dedup keys from previous runs
    for key in r.keys("dedup:*"):
        r.delete(key)
    info("Cleaned stream and dedup keys")
    assert r.xlen(STREAM_RAW_LOGS) == 0
    ok("Stream is empty")

    # ── Test 1: 10 identical logs → 1 stream entry ──────────
    head("Test 1 — 10 identical logs must produce exactly 1 stream entry")
    info(f"Sending log 10× rapidly: '{IDENTICAL_LOG['message']}'")

    results = []
    for i in range(10):
        result = firewall.check(IDENTICAL_LOG)
        results.append(result)
        if result == "PASS":
            writer.write(IDENTICAL_LOG)
        info(f"  Attempt #{i+1:02d}: firewall → {result}")

    stream_len = r.xlen(STREAM_RAW_LOGS)
    info(f"XLEN logs:raw = {stream_len} (expected 1)")

    if stream_len == 1:
        ok(f"XLEN logs:raw = {stream_len}  ← deduplication working correctly")
    else:
        fail(f"XLEN logs:raw = {stream_len}  ← expected 1, dedup is BROKEN")

    assert results[0] == "PASS",    f"First attempt should be PASS, got {results[0]}"
    assert all(r == "DROPPED" for r in results[1:]), "Attempts 2-10 should all be DROPPED"
    ok("First attempt: PASS, attempts 2-10: all DROPPED")

    # ── Test 2: Dedup counter == 10 ─────────────────────────
    head("Test 2 — Dedup counter must equal 10")
    count = firewall.get_occurrence_count(IDENTICAL_LOG)
    info(f"dedup counter for this fingerprint = {count} (expected 10)")

    if count == 10:
        ok(f"Counter = {count}  ← all 10 occurrences tracked correctly")
    else:
        fail(f"Counter = {count}  ← expected 10")

    # ── Test 3: Unique logs always PASS ─────────────────────
    head("Test 3 — Different messages must always PASS (no false positives)")
    r.delete(STREAM_RAW_LOGS)
    for key in r.keys("dedup:*"):
        r.delete(key)

    res_a = firewall.check(UNIQUE_LOG_A)
    res_b = firewall.check(UNIQUE_LOG_B)
    info(f"Unique log A → {res_a}")
    info(f"Unique log B → {res_b}")

    assert res_a == "PASS", f"Unique log A should PASS, got {res_a}"
    assert res_b == "PASS", f"Unique log B should PASS, got {res_b}"
    ok("Both unique logs: PASS  ← no false positives")

    # ── Test 4: TTL is set on dedup keys ─────────────────────
    head("Test 4 — Dedup keys must have TTL (auto-expire)")
    r.delete(STREAM_RAW_LOGS)
    for key in r.keys("dedup:*"):
        r.delete(key)

    firewall.check(IDENTICAL_LOG)
    fp = DeduplicationFirewall._fingerprint(IDENTICAL_LOG)
    ttl = r.ttl(f"dedup:{fp}")
    info(f"TTL on dedup key = {ttl}s (expected > 0)")

    if ttl > 0:
        ok(f"TTL = {ttl}s  ← key will auto-expire correctly")
    else:
        fail(f"TTL = {ttl}  ← key has no expiry, dedup window will never reset")

    # ── Summary ──────────────────────────────────────────────
    head("=" * 60)
    head(f"  {GREEN}ALL TESTS PASSED{RESET} — Deduplication firewall verified")
    head("=" * 60)
    print()


if __name__ == "__main__":
    run_tests()
