"""
generator/scenarios.py
-----------------------
Each scenario is a generator function that yields log message dicts.
The log_generator.py engine calls these and stamps the full log envelope.

Scenarios:
  normal          – realistic INFO/DEBUG traffic
  error_burst     – rapid ERROR flood (DB timeouts, auth failures)
  latency_spike   – WARN logs with high latency_ms
  deployment_event– version bump + associated noise
  db_failure      – DB connection errors, pool exhaustion
  service_crash   – FATAL + OOM messages
"""

import random
from typing import Generator, Dict, Any

from generator.config import (
    SERVICES, HOSTS, ENDPOINTS,
    NORMAL_MESSAGES, VERSIONS,
)

# Type alias for a partial log record (no envelope fields yet)
LogFragment = Dict[str, Any]


# ─────────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────────

def _rand_service() -> str:
    return random.choice(SERVICES)


def _rand_host() -> str:
    return random.choice(HOSTS)


def _rand_endpoint(service: str) -> str:
    return random.choice(ENDPOINTS.get(service, ["/api"]))


def _rand_version() -> str:
    return random.choice(VERSIONS)


def _fill(template: str) -> str:
    """Replace placeholders in message templates with random values."""
    return (
        template
        .replace("{uid}", str(random.randint(1000, 9999)))
        .replace("{oid}", str(random.randint(100000, 999999)))
        .replace("{sku}", str(random.randint(10, 99)))
        .replace("{qty}", str(random.randint(1, 500)))
        .replace("{amount}", f"{random.uniform(5.0, 500.0):.2f}")
        .replace("{service}", _rand_service())
    )


# ─────────────────────────────────────────────
# Scenario: normal
# ─────────────────────────────────────────────

def normal() -> Generator[LogFragment, None, None]:
    """Steady-state INFO traffic — logins, payments, orders."""
    levels = ["INFO"] * 8 + ["DEBUG"] * 2  # 80 % INFO, 20 % DEBUG
    while True:
        service = _rand_service()
        messages = NORMAL_MESSAGES.get(service, ["Request handled successfully"])
        yield {
            "service":  service,
            "level":    random.choice(levels),
            "message":  _fill(random.choice(messages)),
            "host":     _rand_host(),
            "version":  _rand_version(),
            "endpoint": _rand_endpoint(service),
            "latency_ms": random.randint(20, 300),
        }


# ─────────────────────────────────────────────
# Scenario: error_burst
# ─────────────────────────────────────────────

ERROR_BURST_MESSAGES = [
    "DB connection timeout after 30s",
    "Authentication token expired for user {uid}",
    "Failed to acquire database connection from pool",
    "Redis connection refused on port 6379",
    "Downstream service {service} returned 503",
    "Request to /api/users timed out after 5000ms",
    "SQL query exceeded max execution time",
    "Connection pool exhausted: 0 connections available",
]


def error_burst() -> Generator[LogFragment, None, None]:
    """Rapid ERROR flood – simulates an incident spike."""
    while True:
        service = random.choice(["user-service", "payment-service", "order-service"])
        yield {
            "service":  service,
            "level":    "ERROR",
            "message":  _fill(random.choice(ERROR_BURST_MESSAGES)),
            "host":     _rand_host(),
            "version":  _rand_version(),
            "endpoint": _rand_endpoint(service),
            "latency_ms": random.randint(3000, 8000),
        }


# ─────────────────────────────────────────────
# Scenario: latency_spike
# ─────────────────────────────────────────────

LATENCY_MESSAGES = [
    "Slow query detected: {latency}ms on users table",
    "Response time degraded on endpoint /api/payments",
    "Cache miss rate elevated – falling back to DB",
    "API response time exceeded SLA threshold",
    "N+1 query pattern detected in order service",
    "Database replica lag: 2800ms behind primary",
]


def latency_spike() -> Generator[LogFragment, None, None]:
    """WARN-level logs with high latency_ms – degraded performance."""
    while True:
        service = _rand_service()
        latency = random.randint(2100, 9000)
        msg = _fill(random.choice(LATENCY_MESSAGES))
        msg = msg.replace("{latency}", str(latency))
        yield {
            "service":  service,
            "level":    random.choice(["WARN", "WARN", "ERROR"]),
            "message":  msg,
            "host":     _rand_host(),
            "version":  _rand_version(),
            "endpoint": _rand_endpoint(service),
            "latency_ms": latency,
        }


# ─────────────────────────────────────────────
# Scenario: deployment_event
# ─────────────────────────────────────────────

DEPLOY_MESSAGES = [
    "Deployment started: version {version}",
    "Rolling update initiated for {service}",
    "Health check failed during deployment of {version}",
    "Pod restart detected after deployment",
    "Config map updated for version {version}",
    "Deployment {version} completed successfully",
    "Smoke test passed for {service} version {version}",
    "New template detected post-deployment: unknown_error_pattern",
    "Connection pool reset after deployment",
    "Circuit breaker opened post-deployment of {version}",
]


def deployment_event() -> Generator[LogFragment, None, None]:
    """Deployment lifecycle: startup noise, health check failures, new templates."""
    new_version = random.choice(VERSIONS)
    levels_weight = ["INFO"] * 5 + ["WARN"] * 3 + ["ERROR"] * 2
    while True:
        service = _rand_service()
        msg = _fill(
            random.choice(DEPLOY_MESSAGES)
            .replace("{version}", new_version)
        )
        yield {
            "service":  service,
            "level":    random.choice(levels_weight),
            "message":  msg,
            "host":     _rand_host(),
            "version":  new_version,
            "endpoint": _rand_endpoint(service),
            "latency_ms": random.randint(100, 4000),
        }


# ─────────────────────────────────────────────
# Scenario: db_failure
# ─────────────────────────────────────────────

DB_FAILURE_MESSAGES = [
    "DB connection timeout after 30s",
    "Failed to acquire database connection from pool",
    "Connection pool exhausted: 0 connections available",
    "Primary DB unreachable – attempting failover",
    "Replica lag exceeded 5000ms – read fallback disabled",
    "Transaction rollback due to deadlock on table orders",
    "SQL constraint violation: duplicate key in users",
    "DB disk usage at 95% – writes may fail",
    "OOM: database process killed by OS",
    "MySQL server has gone away",
]


def db_failure() -> Generator[LogFragment, None, None]:
    """Database layer failures – connection errors, pool exhaustion, OOM."""
    db_services = ["user-service", "payment-service", "order-service", "inventory-service"]
    while True:
        service = random.choice(db_services)
        level = random.choice(["ERROR", "ERROR", "FATAL"])
        yield {
            "service":  service,
            "level":    level,
            "message":  random.choice(DB_FAILURE_MESSAGES),
            "host":     _rand_host(),
            "version":  _rand_version(),
            "endpoint": _rand_endpoint(service),
            "latency_ms": random.randint(5000, 30000),
        }


# ─────────────────────────────────────────────
# Scenario: service_crash
# ─────────────────────────────────────────────

CRASH_MESSAGES = [
    "FATAL: Segmentation fault in worker process",
    "OOM: process killed – out of memory",
    "FATAL: unhandled exception in main thread",
    "Process exited with code 137 (OOM kill)",
    "FATAL: stack overflow in recursive call",
    "Critical: file descriptor limit reached (ulimit)",
    "FATAL: SSL certificate verification failed – aborting",
    "Kernel OOM killer invoked against pid {uid}",
    "FATAL: disk write failed – filesystem read-only",
    "Service {service} crashed – restarting container",
]


def service_crash() -> Generator[LogFragment, None, None]:
    """FATAL / OOM messages – service-down indicators."""
    while True:
        service = _rand_service()
        yield {
            "service":  service,
            "level":    "FATAL",
            "message":  _fill(random.choice(CRASH_MESSAGES)),
            "host":     _rand_host(),
            "version":  _rand_version(),
            "endpoint": _rand_endpoint(service),
            "latency_ms": 0,
        }


# ─────────────────────────────────────────────
# Registry — maps scenario name → generator factory
# ─────────────────────────────────────────────

SCENARIO_REGISTRY: Dict[str, Any] = {
    "normal":           normal,
    "error_burst":      error_burst,
    "latency_spike":    latency_spike,
    "deployment_event": deployment_event,
    "db_failure":       db_failure,
    "service_crash":    service_crash,
}
