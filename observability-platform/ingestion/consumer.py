"""
ingestion/consumer.py
----------------------
Reads structured log JSON from stdin (line-by-line) and passes each
log through the Deduplication Firewall before writing to Redis Stream.

Pipe usage (recommended in Docker):
    python generator/run.py --scenario error_burst --rate 20 \
        | python ingestion/consumer.py

The consumer reads stdin continuously, applies the firewall, and pushes
PASS logs to the Redis Stream. It prints a stats summary every N lines.
"""

import json
import signal
import sys
from typing import Optional

import redis as redis_lib

from ingestion.firewall import DeduplicationFirewall
from ingestion.stream_writer import StreamWriter
from shared.config import REDIS_URL
from shared.logger import get_logger

log = get_logger("ingestion.consumer")

_STATS_EVERY = 100   # print summary every N logs processed
_running = True


def _handle_shutdown(signum, frame):
    global _running
    log.info("Shutdown signal received – stopping consumer.")
    _running = False


signal.signal(signal.SIGINT, _handle_shutdown)
signal.signal(signal.SIGTERM, _handle_shutdown)


def run(redis_url: Optional[str] = None) -> None:
    """
    Main consumer loop.

    Reads newline-delimited JSON from stdin.
    Each JSON object is a log entry produced by the generator.
    """
    r = redis_lib.from_url(redis_url or REDIS_URL, decode_responses=True)
    firewall = DeduplicationFirewall(r)
    writer = StreamWriter(r)

    total = 0
    passed = 0
    dropped = 0

    log.info("Ingestion consumer started — reading from stdin")

    for raw_line in sys.stdin:
        if not _running:
            break

        raw_line = raw_line.strip()
        if not raw_line:
            continue

        try:
            entry = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            log.error(f"Invalid JSON received: {exc} | raw={raw_line[:120]}")
            continue

        total += 1
        result = firewall.check(entry)

        if result == "PASS":
            try:
                writer.write(entry)
                passed += 1
            except redis_lib.RedisError as exc:
                log.error(f"Stream write failed: {exc}")
        else:
            dropped += 1

        # Periodic stats
        if total % _STATS_EVERY == 0:
            dedup_rate = (dropped / total * 100) if total else 0
            log.info(
                f"Stats | total={total} passed={passed} "
                f"dropped={dropped} dedup_rate={dedup_rate:.1f}% "
                f"stream_len={writer.stream_length()}"
            )

    log.info(
        f"Consumer stopped | total={total} passed={passed} "
        f"dropped={dropped} stream_len={writer.stream_length()}"
    )
