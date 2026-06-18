"""
shared/config.py
----------------
Central configuration for all platform services.
All values are read from environment variables with sensible defaults.
"""

import os

# ---------------------------------------------------------------------------
# Redis
# ---------------------------------------------------------------------------
REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# ---------------------------------------------------------------------------
# Redis Streams
# ---------------------------------------------------------------------------
STREAM_RAW_LOGS: str = os.getenv("STREAM_RAW_LOGS", "logs:raw")
STREAM_PROCESSED: str = os.getenv("STREAM_PROCESSED", "logs:processed")
STREAM_ANOMALIES: str = os.getenv("STREAM_ANOMALIES", "logs:anomalies")

# Consumer group names
CONSUMER_GROUP_PROCESSOR: str = "processor-group"
CONSUMER_GROUP_DETECTION: str = "detection-group"

# ---------------------------------------------------------------------------
# Deduplication Firewall
# ---------------------------------------------------------------------------
DEDUP_TTL_SECONDS: int = int(os.getenv("DEDUP_TTL_SECONDS", "60"))

# ---------------------------------------------------------------------------
# Generator defaults
# ---------------------------------------------------------------------------
GENERATOR_DEFAULT_RATE: float = float(os.getenv("GENERATOR_RATE", "5.0"))   # logs/sec
GENERATOR_DEFAULT_DURATION: int = int(os.getenv("GENERATOR_DURATION", "0")) # 0 = infinite
