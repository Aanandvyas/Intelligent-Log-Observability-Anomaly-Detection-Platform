"""
ingestion/run.py
-----------------
Entry point for the ingestion service.

In Docker this service is piped from the generator:
    generator → stdout → ingestion stdin → Redis Stream

Standalone usage (reads from stdin):
    python ingestion/run.py

Piped usage:
    python generator/run.py --scenario normal --rate 10 | python ingestion/run.py
"""

import os
import sys

# Allow running from repo root without installing the package
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ingestion.consumer import run

if __name__ == "__main__":
    run()
