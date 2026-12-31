# Architecture

```mermaid
flowchart LR
  U[Browser] -->|HTTP + token| A[FastAPI: web page and API]
  A -->|reserve credit, create job| D[(PostgreSQL)]
  A -->|job ID| R[(Redis queue)]
  R --> W[Celery worker + sweeper]
  W -->|capture or release| D
  P[Prometheus] -->|scrape| A
  P -->|scrape| F[Frontend probe]
  F -->|check config and health| A
  G[Grafana] --> P
```

There is no edge layer in this submission. A production design would put a WAF and rate limiter in front of the API.

## Credit flow
1. One transaction creates the job (unique per user and idempotency key), takes 1 credit only if available, and records a reservation.
2. Success: reservation becomes `captured`.
3. Final failure (after 3 retries): reservation becomes `released` and the credit is returned.
4. Capture and release only act on `reserved`, so repeats do nothing.

## Reconciliation of stuck jobs
Every 15 s a sweeper refunds jobs `running` for over 10 minutes or `queued` for over 30, based on `updated_at`.

## Trust boundaries
```mermaid
flowchart LR
  subgraph Untrusted
    U[Browser, scripts, bots]
  end
  subgraph Application
    A[API: authentication, ownership, role checks]
  end
  subgraph Private["Private Compose network"]
    D[(Postgres)]
    R[(Redis)]
    W[Worker]
  end
  U --> A --> D
  A --> R --> W --> D
```
Postgres and Redis publish no ports. API, Grafana and Prometheus ports are bound to 127.0.0.1.