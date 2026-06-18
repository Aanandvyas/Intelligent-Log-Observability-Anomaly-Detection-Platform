"""
generator/log_generator.py
---------------------------
Core log generation engine.

Responsibilities:
  - Wraps scenario generators with the full OpenTelemetry-style log envelope
  - Applies rate limiting (logs/sec)
  - Supports output to stdout (JSON) or directly to Redis Stream
  - Handles graceful shutdown on SIGINT / SIGTERM

Timestamp convention (enforced here, never local time):
  Always: datetime.utcnow().isoformat() + "Z"
  Example: "2026-06-18T06:00:00.123456Z"

UUID for trace_id:
  Uses Python built-in `uuid` module — no pip install needed.
  str(uuid.uuid4()) → "550e8400-e29b-41d4-a716-446655440000"
"""

import json
import signal
import sys
import time
import uuid                        # built-in, no install needed
from datetime import datetime      # UTC only — see _build_log()
from typing import Optional

import redis as redis_lib

from generator.scenarios import SCENARIO_REGISTRY
from shared.config import REDIS_URL, STREAM_RAW_LOGS
from shared.logger import get_logger

log = get_logger("generator")


# ─────────────────────────────────────────────────────────
# Log envelope builder
# ─────────────────────────────────────────────────────────

def _build_log(fragment: dict) -> dict:
    """
    Merge a scenario fragment with the required OpenTelemetry envelope fields.

    Every log produced by this platform MUST have:
        timestamp, trace_id, service, level, message, host, version, endpoint

    Timestamp is ALWAYS UTC with Z suffix:
        datetime.utcnow().isoformat() + "Z"
        → "2026-06-18T06:00:00.123456Z"
    Never use local time or timezone-aware objects here.
    """
    return {
        "timestamp":  datetime.utcnow().isoformat() + "Z",   # ← always UTC + Z
        "trace_id":   str(uuid.uuid4()),                      # built-in uuid module
        "service":    fragment.get("service", "unknown-service"),
        "level":      fragment.get("level", "INFO"),
        "message":    fragment.get("message", ""),
        "host":       fragment.get("host", "server-1"),
        "version":    fragment.get("version", "1.0.0"),
        "endpoint":   fragment.get("endpoint", "/"),
        # Extended field – not in core schema but useful for feature builder
        "latency_ms": fragment.get("latency_ms", 0),
    }


# ─────────────────────────────────────────────────────────
# Redis Stream writer (lazy init)
# ─────────────────────────────────────────────────────────

_redis_client: Optional[redis_lib.Redis] = None


def _get_redis() -> redis_lib.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis_lib.from_url(REDIS_URL, decode_responses=True)
    return _redis_client


def _push_to_stream(log_entry: dict) -> None:
    """Push a log dict to Redis Stream as flat string fields."""
    r = _get_redis()
    # Redis XADD requires flat dict of str → str
    r.xadd(STREAM_RAW_LOGS, {k: str(v) for k, v in log_entry.items()})


# ─────────────────────────────────────────────────────────
# Main generator loop
# ─────────────────────────────────────────────────────────

_running = True


def _handle_shutdown(signum, frame):
    global _running
    log.info("Shutdown signal received – stopping generator.")
    _running = False


signal.signal(signal.SIGINT, _handle_shutdown)
signal.signal(signal.SIGTERM, _handle_shutdown)


def run(
    scenario: str = "normal",
    rate: float = 5.0,
    duration: int = 0,
    output: str = "stdout",
) -> None:
    """
    Run the log generator.

    Args:
        scenario : One of the keys in SCENARIO_REGISTRY.
        rate     : Logs per second to emit.
        duration : Total seconds to run (0 = infinite).
        output   : "stdout" to print JSON, "redis" to push to stream.
    """
    if scenario not in SCENARIO_REGISTRY:
        print(
            f"Unknown scenario '{scenario}'. "
            f"Available: {list(SCENARIO_REGISTRY.keys())}",
            file=sys.stderr,
        )
        sys.exit(1)

    scenario_gen = SCENARIO_REGISTRY[scenario]()
    interval = 1.0 / max(rate, 0.001)
    start_time = time.monotonic()
    count = 0

    log.info(
        f"Generator started | scenario={scenario} rate={rate}/s "
        f"duration={'∞' if duration == 0 else f'{duration}s'} output={output}"
    )

    while _running:
        # Duration check
        if duration > 0 and (time.monotonic() - start_time) >= duration:
            log.info(f"Duration {duration}s reached – stopping. Total logs: {count}")
            break

        # Get next log fragment from scenario
        fragment = next(scenario_gen)
        entry = _build_log(fragment)
        count += 1

        if output == "redis":
            try:
                _push_to_stream(entry)
            except Exception as exc:
                log.error(f"Failed to push to Redis Stream: {exc}")
        else:
            # stdout — pretty single-line JSON
            print(json.dumps(entry), flush=True)

        time.sleep(interval)

    log.info(f"Generator stopped. Total logs emitted: {count}")
