## **Intelligent Log Observability & Anomaly Detection Platform** 

A production-inspired observability platform that combines structured logging, OpenTelemetry tracing, statistical anomaly detection, semantic log understanding, and LLMpowered root cause analysis. 

## **Vision** 

Most monitoring tools either: 

- Generate too many alerts 

- Miss unknown failures 

- Lack context for debugging 

Our goal is to build a system that not only detects anomalies but also explains: 

```
What happened?
Why did it happen?
When did it start?
What changed?
What should developers check first?
```

Inspired by Datadog, New Relic, Splunk, and modern AI-assisted observability platforms. 

## **Core Design Principles** 

## **1. Detection Before Explanation** 

LLMs are excellent at explaining incidents. 

LLMs are not ideal for real-time anomaly detection. 

Therefore: 

```
Detection Layer
        ↓
Anomaly Found
```

1 

```
        ↓
```

```
LLM Explanation Layer
```

The LLM never decides whether an anomaly exists. 

It explains anomalies already detected by the system. 

## **2. Structured Data First** 

Avoid feeding raw logs directly to AI. 

Bad: 

```
ERROR DB timeout
INFO User login
WARN Retry attempt
...
```

Good: 

```
{
"error_count":18,
"avg_latency":2400,
"new_templates":4,
"deployment_age_minutes":3
}
```

Structured features produce more stable and reliable results. 

## **3. Reduce Noise Early** 

Before logs reach expensive processing layers: 

- Deduplicate repeated events 

- Preserve ERROR/WARN/FATAL 

- Remove excessive noise 

- Aggregate repetitive messages 

This reduces infrastructure cost and alert fatigue. 

2 

## **High-Level Architecture** 

```
Application Services
        │
        ▼
OpenTelemetry
        │
        ▼
Structured Logs + Traces
        │
        ▼
Pre-Ingestion Firewall
(Deduplication Layer)
        │
        ▼
Redis Streams
        │
        ▼
Log Processor
        │
        ▼
Template Extraction
        │
        ▼
Feature Builder
        │
        ▼
Statistical Baseline Engine
        │
        ▼
Isolation Forest
        │
        ▼
Semantic Embedding Engine
        │
        ▼
Correlation Engine
        │
        ▼
Alert Generator
        │
        ▼
Dashboard + Slack
        │
```

3 

```
        ▼
```

```
LLM Root Cause Analysis
```

## **Phase 1: Observability Foundation** 

## **OpenTelemetry Integration** 

Every request receives a Trace ID. 

Example: 

```
User Login
    │
    ▼
Auth Service
    │
    ▼
User Service
    │
    ▼
Database
```

All events share: 

```
trace_id = abc123
```

Benefits: 

- Request correlation 

- Root cause tracking 

- Service dependency visibility 

- Faster debugging 

## **Structured Logging Format** 

Every log should contain: 

4 

```
{
"timestamp":"...",
"trace_id":"...",
"service":"user-service",
"level":"ERROR",
"message":"DB connection timeout",
"host":"server-3",
"version":"1.5.0",
"endpoint":"/api/users"
}
```

## **Phase 2: Log Ingestion Layer** 

## **Pre-Ingestion Firewall** 

Purpose: 

Reduce processing cost. Example: 

Incoming: 

```
DB timeout
DB timeout
DB timeout
DB timeout
```

Stored: 

```
DB timeout × 4
```

Benefits: 

- Lower storage usage 

- Lower embedding cost 

- Faster processing 

5 

## **Redis Streams** 

Purpose: 

Reliable event buffering. 

Why? 

Traffic spikes: 

```
100 logs/sec
↓
10000 logs/sec
```

Redis absorbs bursts while processors continue consuming. 

## **Phase 3: Template Extraction** 

Raw logs are converted into templates. 

Example: 

```
User 123 login failed
User 456 login failed
User 789 login failed
```

Template: 

```
User <*> login failed
```

Template ID: 

```
template_17
```

Benefits: 

- Reduced dimensionality 

- Easier clustering 

- Better statistical analysis 

6 

## **Feature Builder** 

Every log becomes structured features. 

Example: 

```
{
"template_id":17,
"error_count_1m":12,
"latency_ms":2400,
"deployment_age":180,
"host":"server-3"
}
```

## **Metadata Enrichment** 

Every event is enriched with: 

## **Deployment Metadata** 

```
Version
Deployment Time
Time Since Deploy
```

## **Infrastructure Metadata** 

```
Host
Container
Pod
Region
```

## **Trace Metadata** 

```
Trace ID
Span ID
Parent Service
```

7 

## **Phase 4: Statistical Baseline Engine** 

The first anomaly layer. 

## **Normal Baseline** 

Example: 

```
Average Error Rate = 2/min
Average Latency = 120ms
Template Frequency:
Template_17 = 100/day
```

Stored in Redis. 

## **Deviation Detection** 

Current: 

```
Error Rate = 25/min
Latency = 2400ms
```

Result: 

```
Deviation Detected
```

No AI required. 

## **Rule Engine** 

Fast deterministic checks. 

Examples: 

8 

## **Error Burst** 

```
> 5 ERROR logs in 60 seconds
```

## **Latency Spike** 

```
Latency > 2000ms
```

## **Critical Keywords** 

```
FATAL
OOM
Segmentation Fault
```

## **New Error Signature** 

```
Template never seen before
```

## **Phase 5: Unsupervised ML Layer** 

## **Isolation Forest** 

Primary ML anomaly detector. 

Input: 

```
Error Rate
Latency
Template Frequency
Deployment Age
Similarity Score
```

Output: 

9 

```
Anomaly Score
```

Benefits: 

- No labeled dataset required 

- Lightweight 

- Fast inference 

## **Optional Clustering Layer** 

K-Means or DBSCAN. 

Purpose: 

Group similar log events. 

Example: 

```
Cluster A → Login Events
Cluster B → Payment Events
Cluster C → DB Events
```

Logs outside clusters become anomaly candidates. 

## **Phase 6: Semantic Understanding** 

Purpose: 

Detect unusual log meanings. 

## **Embedding Model** 

Model: 

```
all-MiniLM-L6-v2
```

10 

Why: 

- Lightweight 

- Fast 

- Strong semantic quality 

- Suitable for real-time systems 

## **Baseline Embedding** 

Normal log templates: 

```
User Login Success
Payment Completed
Order Created
```

Generate average embedding. 

Store in Redis: 

```
baseline_embedding
```

## **Semantic Anomaly** 

Incoming log: 

```
Memory allocator corrupted
```

Similarity: 

```
0.31
```

Threshold: 

```
0.65
```

Result: 

11 

```
Semantic Anomaly
```

## **Phase 7: Correlation Engine** 

The most valuable layer. 

Instead of: 

```
DB timeout detected
```

System finds relationships. 

Example: 

```
Deployment 1.5.0
        ↓
CPU Spike
        ↓
DB Timeout
        ↓
API Failure
```

Output: 

```
Likely caused by deployment 1.5.0
```

## **Phase 8: Alert Generation** 

Alert severity determined by: 

- Rule Violations 

- Isolation Forest Score 

- Semantic Similarity 

- Correlation Confidence 

12 

## **Alert Levels** 

## **LOW** 

Only semantic anomaly. 

## **MEDIUM** 

Minor statistical deviation. 

## **HIGH** 

Error bursts or repeated failures. 

## **CRITICAL** 

System outage indicators. 

## **Slack Alert Example** 

`HIGH ANOMALY DETECTED Service: User Service Issue: Database Connection Timeout Occurrences: 18 in last 60 seconds Latency: 2400ms Deployment: v1.5.0 (3 min ago) Recommended Action: Check database connection pool.` 

13 

## **Phase 9: LLM Investigation Layer** 

Purpose: 

Human-friendly incident analysis. 

NOT anomaly detection. 

## **Workflow** 

Developer asks: 

```
Why did checkout fail today?
```

System retrieves: 

- Relevant logs 

- Related traces 

- Deployment metadata 

- Infrastructure metrics 

- Existing anomalies 

Only then sends context to LLM. 

## **Structured Prompt** 

```
Incident Summary:
Error Rate: 25/min
Latency: 2400ms
Deployment Age: 3 min
New Templates: 2
Explain probable root cause.
```

14 

## **Expected Output** 

```
Probable Root Cause:
```

```
A recent deployment introduced increased database load.
```

```
Evidence:
```

```
1. Error rate increased immediately after deployment.
```

```
2. Database latency increased from 120ms to 2400ms.
```

`3. New timeout-related templates appeared.` 

```
Recommended Actions:
```

`1. Check connection pool settings.` 

`2. Review deployment changes.` 

`3. Inspect DB CPU usage.` 

## **Dashboard Features** 

## **Live Log Stream** 

```
INFO
WARN
ERROR
```

Real-time updates. 

## **Anomaly Feed** 

```
DB Timeout
OOM Error
API Failure
```

15 

## **Metrics** 

```
Error Rate
Latency
Requests/sec
Uptime
```

## **Trace Explorer** 

Search by: 

```
Trace ID
Request ID
Service
Endpoint
```

## **Tech Stack** 

|Layer|Technology|
|---|---|
|Tracing|OpenTelemetry|
|Ingestion|Python|
|Queue|Redis Streams|
|Template Extraction|Drain|
|Cache|Redis|
|Backend|FastAPI|
|Dashboard|React|
|Charts|Recharts|
|ML|Scikit-Learn|
|Embeddings|Sentence Transformers|
|LLM Layer|OpenAI / Llama / Mistral|
|Containerization|Docker Compose|



16 

## **Final Goal** 

Build a lightweight observability platform capable of: 

- Real-time monitoring 

- Noise reduction 

- Statistical anomaly detection 

- Semantic anomaly detection 

- Deployment-aware incident detection 

- Trace correlation 

- LLM-assisted root cause analysis 

This system is designed to demonstrate concepts used by modern observability platforms such as Datadog, New Relic, Splunk, and Grafana while remaining practical for a student or portfolio project. 

17 

## Additional Production Considerations

### Cold Start Strategy

Isolation Forest requires a baseline of normal behavior before anomaly scoring becomes reliable.

Implementation:

* Run in learning mode for the first 3 days.
* Collect statistical features and normal templates.
* Build the initial baseline.
* Enable anomaly scoring after baseline generation.

This prevents excessive false positives during system startup.

---

### Baseline Drift Refresh

System behavior changes over time.

To prevent stale baselines:

* Recalculate statistical baselines every 24 hours.
* Use a rolling 7-day observation window.
* Update:

  * Error-rate baselines
  * Latency baselines
  * Template-frequency baselines

This allows the platform to adapt to evolving traffic patterns.

---

### Alert Deduplication

Repeated alerts create alert fatigue.

Implementation:

* Same anomaly type is suppressed for 30 minutes.
* Store alert fingerprints in Redis.
* New occurrences increment counters but do not trigger additional notifications.

Example:

DB Timeout Alert

Occurrences:
18 → 45 → 82

One alert is updated rather than sending multiple alerts.

---

### Synthetic Log Generator

A dedicated testing component generates:

* Normal traffic
* Error bursts
* Latency spikes
* Deployment events
* Database failures
* Service crashes

Benefits:

* Repeatable testing
* Easier demonstrations
* Faster development
* Reliable benchmark scenarios

---

### Simple Correlation Groups

Version 1 correlation strategy:

* All anomalies occurring within 60 seconds of a deployment belong to the same correlation group.
* Related anomalies are displayed together.

Example:

Deployment v1.5
↓
CPU Spike
↓
DB Timeout
↓
API Errors

Correlation Group #17
