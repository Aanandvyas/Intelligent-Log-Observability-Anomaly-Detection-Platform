"""
ingestion/stream_writer.py
---------------------------
Thin wrapper around redis XADD to publish deduplicated logs
into the  logs:raw  Redis Stream.

Redis Stream notes:
  • XADD auto-generates the message ID (timestamp + sequence)
  • All values must be strings — we coerce non-strings before push
  • MAXLEN with APPROX keeps the stream from growing unbounded (~10k entries)
"""

import redis as redis_lib

from shared.config import STREAM_RAW_LOGS
from shared.logger import get_logger

log = get_logger("ingestion.stream_writer")

# Soft cap: keep at most ~10,000 messages in the stream (APPROX for performance)
_STREAM_MAXLEN = 10_000


class StreamWriter:
    """
    Writes log dicts to the Redis Stream  logs:raw.

    Args:
        redis_client : Open redis.Redis connection (decode_responses=True).
        stream_name  : Stream key (defaults to shared.config.STREAM_RAW_LOGS).
        maxlen       : Approximate max stream length for memory safety.
    """

    def __init__(
        self,
        redis_client: redis_lib.Redis,
        stream_name: str = STREAM_RAW_LOGS,
        maxlen: int = _STREAM_MAXLEN,
    ) -> None:
        self._r = redis_client
        self._stream = stream_name
        self._maxlen = maxlen

    def write(self, log_entry: dict) -> str:
        """
        Push a log entry to the Redis Stream.

        Returns the Redis-assigned message ID (e.g. "1718700000000-0").
        Raises redis.RedisError on connection failure.
        """
        # Redis XADD requires all values to be strings
        flat = {k: str(v) for k, v in log_entry.items()}

        msg_id = self._r.xadd(
            self._stream,
            flat,
            maxlen=self._maxlen,
            approximate=True,
        )

        log.debug(
            f"STREAM WRITE | id={msg_id} stream={self._stream} "
            f"service={log_entry.get('service')} level={log_entry.get('level')}"
        )
        return msg_id

    def stream_length(self) -> int:
        """Return the current number of entries in the stream."""
        return self._r.xlen(self._stream)
