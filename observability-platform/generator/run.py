"""
generator/run.py
-----------------
CLI entry point for the synthetic log generator.

Usage:
    python generator/run.py [OPTIONS]

Options:
    --scenario   Scenario name (default: normal)
                 Choices: normal | error_burst | latency_spike |
                          deployment_event | db_failure | service_crash
    --rate       Logs per second (default: 5.0)
    --duration   Run for N seconds, then stop. 0 = infinite (default: 0)
    --output     Output target: stdout | redis (default: stdout)

Examples:
    # Stream normal traffic to stdout at 10 logs/sec
    python generator/run.py --scenario normal --rate 10

    # Simulate an error burst for 30 seconds, push to Redis
    python generator/run.py --scenario error_burst --rate 20 --duration 30 --output redis

    # DB failure scenario, infinite, push to Redis
    python generator/run.py --scenario db_failure --output redis
"""

import argparse
import sys
import os

# Allow running from repo root without installing the package
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from generator.log_generator import run
from generator.scenarios import SCENARIO_REGISTRY


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Synthetic Log Generator — Intelligent Observability Platform",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--scenario",
        type=str,
        default="normal",
        choices=list(SCENARIO_REGISTRY.keys()),
        help="Log scenario to simulate (default: normal)",
    )
    parser.add_argument(
        "--rate",
        type=float,
        default=5.0,
        help="Logs per second to emit (default: 5.0)",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=0,
        help="Run for N seconds then stop. 0 = run indefinitely (default: 0)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="stdout",
        choices=["stdout", "redis"],
        help="Output target: stdout or redis stream (default: stdout)",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    run(
        scenario=args.scenario,
        rate=args.rate,
        duration=args.duration,
        output=args.output,
    )
