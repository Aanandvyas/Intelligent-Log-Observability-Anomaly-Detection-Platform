# 🔭 Intelligent Log Observability & Anomaly Detection Platform

> A production-grade observability system combining **statistical anomaly detection**, **ML (Isolation Forest)**, **semantic embeddings**, and **LLM-powered root cause analysis**.

---

## 🧠 Core Principle — Never Break This

```
Detection Layer  →  finds the problem   (statistics + ML)
LLM Layer        →  explains the problem (after detection)
```

> ⚠️ **LLM never decides if an anomaly exists. It only explains anomalies already detected.**

---

## 🏗️ Architecture Overview

```
Application Services
        │
        ▼
OpenTelemetry (trace_id on every request)
        │
        ▼
Structured Logs + Traces
        │
        ▼
Pre-Ingestion Firewall  ◄── Deduplication (Redis, TTL=60s)
        │
        ▼
Redis Streams  (logs:raw)
        │
        ▼
Log Processor  ◄── Drain3 Template Extraction
        │
        ▼
Feature Builder  ◄── {template_id, error_count_1m, latency_ms, deployment_age, host}
        │
        ▼
Statistical Baseline Engine  ◄── Redis baselines, Rule Engine
        │
        ▼
Isolation Forest (ML Layer)  ◄── anomaly score
        │
        ▼
Semantic Embedding Engine  ◄── all-MiniLM-L6-v2, similarity < 0.65 = anomaly
        │
        ▼
Correlation Engine  ◄── 60s deployment window rule
        │
        ▼
Alert Generator  ◄── LOW / MEDIUM / HIGH / CRITICAL + Slack
        │
        ▼
LLM Root Cause Analysis  ◄── OpenAI gpt-3.5-turbo (explain only)
        │
        ▼
React Dashboard + Recharts
```

---

## 📦 Tech Stack

| Layer | Technology |
|---|---|
| Language | Python |
| API | FastAPI |
| Queue | Redis Streams |
| Cache | Redis |
| Template Extraction | Drain3 |
| ML | Scikit-learn (Isolation Forest) |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) |
| LLM | OpenAI API (gpt-3.5-turbo) |
| Frontend | React + Recharts |
| Containerization | Docker Compose |

> ❌ Not used: Kafka, Kubernetes, Elasticsearch, ChromaDB, Qdrant, any vector DB

---

## 📁 Project Structure

```
observability-platform/
├── generator/          # Synthetic log generator (6 scenario modes)
├── ingestion/          # Pre-ingestion deduplication firewall + Redis Streams
├── processor/          # Drain3 template extraction + Feature builder
├── detection/          # Statistical baseline engine + Isolation Forest
├── semantic/           # MiniLM semantic embedding engine
├── correlation/        # Correlation engine (60s deployment window)
├── alerts/             # Alert deduplication + Slack webhook
├── llm/                # LLM root cause analysis (OpenAI)
├── api/                # FastAPI backend
├── dashboard/          # React + Recharts frontend
├── shared/             # Shared utilities (config, logger)
├── docker-compose.yml
├── requirements.txt
└── README.md
```

---

## 📋 Log Schema

Every log emitted by the platform follows this exact structure:

```json
{
  "timestamp": "2026-06-18T11:00:00.000000+00:00",
  "trace_id": "550e8400-e29b-41d4-a716-446655440000",
  "service": "user-service",
  "level": "ERROR",
  "message": "DB connection timeout",
  "host": "server-3",
  "version": "1.5.0",
  "endpoint": "/api/users"
}
```

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- Python 3.10+

### Run with Docker Compose

```bash
cd observability-platform
docker-compose up --build
```

### Run locally (dev mode)

```bash
pip install -r requirements.txt

# Terminal 1 — Start Redis
docker run -p 6379:6379 redis:7-alpine

# Terminal 2 — Start log generator (normal traffic)
python generator/run.py --scenario normal --rate 5

# Terminal 3 — Start ingestion firewall
python ingestion/run.py

# Terminal 4 — Start FastAPI backend
uvicorn api.main:app --reload --port 8000
```

---

## 🗓️ Build Progress

### Week 1 — Foundation ✅ COMPLETE (+ Fixes Applied)

> Generator + Ingestion + Redis Streams

| File | Status | Description |
|---|---|---|
| `shared/config.py` | ✅ Done | Central env-var config for all services |
| `shared/logger.py` | ✅ Done | Structured JSON logger (all services) |
| `generator/config.py` | ✅ Done | Services, hosts, endpoints, versions registry |
| `generator/scenarios.py` | ✅ Done | 6 scenario generators |
| `generator/log_generator.py` | ✅ Done | Core engine — OTel envelope + UTC timestamps + rate limiting |
| `generator/run.py` | ✅ Done | CLI entry point with argparse |
| `generator/Dockerfile` | ✅ Done | Python 3.11-slim image |
| `ingestion/firewall.py` | ✅ Done | SHA-256 dedup firewall (Redis INCR + TTL=60s) |
| `ingestion/stream_writer.py` | ✅ Done | Redis XADD writer (MAXLEN=10k, approx) |
| `ingestion/consumer.py` | ✅ Done | Stdin consumer loop with stats logging |
| `ingestion/run.py` | ✅ Done | Ingestion service entry point |
| `ingestion/Dockerfile` | ✅ Done | Python 3.11-slim image |
| `ingestion/entrypoint.sh` | ✅ Done | Shell pipe: generator → ingestion |
| `docker-compose.yml` | ✅ Done | Redis 7 + generator + ingestion services |
| `requirements.txt` | ✅ Done | All Python dependencies (no uuid — it's built-in) |
| `.env.example` | ✅ Done | Environment variable template |
| `.gitignore` | ✅ Done | Python + env + model artifacts |
| `tests/test_dedup.py` | ✅ Done | Deduplication verification test |

#### ⚙️ Fixes Applied (post-review)

| Fix | Change |
|---|---|
| **Timestamp format** | `datetime.utcnow().isoformat() + "Z"` — always UTC, never local time |
| **UUID** | Confirmed built-in — `import uuid; str(uuid.uuid4())`, no pip install |
| **Dedup test** | `tests/test_dedup.py` — sends same log 10×, asserts `XLEN=1`, counter=10, TTL>0 |

### Week 2 — Template Extraction ⏳ Pending

> Drain3 + Feature Builder

### Week 3 — Statistical Baselines ⏳ Pending

> Rule Engine + Deviation Detection

### Week 4 — Isolation Forest ⏳ Pending

> ML Layer + Cold Start (3-day learning mode)

### Week 5 — Semantic Embeddings ⏳ Pending

> all-MiniLM-L6-v2 + similarity threshold 0.65

### Week 6 — Correlation Engine ⏳ Pending

> 60-second deployment window rule

### Week 7 — LLM RCA ⏳ Pending

> OpenAI gpt-3.5-turbo — explanation only, no detection

### Week 8 — Dashboard + Alerts ⏳ Pending

> React + Recharts + Slack webhook

---

## 🔄 Synthetic Log Generator — Scenarios

| Scenario | Description |
|---|---|
| `normal` | Realistic INFO traffic — logins, payments, orders |
| `error_burst` | Rapid ERROR flood — DB timeouts, auth failures |
| `latency_spike` | WARN logs with high `latency_ms` values |
| `deployment_event` | Version bump + associated noise |
| `db_failure` | DB connection errors, pool exhaustion |
| `service_crash` | FATAL + OOM messages |

```bash
# Examples
python generator/run.py --scenario normal       --rate 10 --duration 60
python generator/run.py --scenario error_burst  --rate 20 --duration 30
python generator/run.py --scenario db_failure   --rate 5
python generator/run.py --scenario service_crash
```

---

## 🛡️ Pre-Ingestion Firewall

**Deduplication logic:**

```
Incoming log
    │
    ▼
SHA-256(service + level + message)  →  fingerprint
    │
    ▼
Redis GET dedup:{fingerprint}
    │
    ├── EXISTS → increment counter, DISCARD (no stream push)
    │
    └── NEW    → SET with TTL=60s, push to Redis Stream logs:raw
```

Same error message seen 50 times in 60 seconds → **1 stream entry, counter=50**.

---

## 📊 Alert Levels

| Level | Trigger |
|---|---|
| LOW | Semantic anomaly only |
| MEDIUM | Minor statistical deviation |
| HIGH | Error bursts or repeated failures |
| CRITICAL | System outage indicators (FATAL, OOM) |

**Alert deduplication:** same anomaly type suppressed for **30 minutes**.

---

## 🔮 Future Scope (not built)

- Elasticsearch for long-term log retention
- ChromaDB for embedding search at scale
- API key authentication
- Docker healthchecks

---

## 📄 License

MIT — Built for learning and portfolio demonstration.
