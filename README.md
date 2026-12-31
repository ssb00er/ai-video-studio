# AI Video Studio (demo)

EDXSO intern assignment. All users, data and the incident are fictional. Video generation is simulated with a 30–90 s sleep.

## Status
| Area | State |
|---|---|
| Job queue, safe credits, retries, refunds, stuck-job sweeper | Done, tested |
| Docker Compose stack | Done; clean-clone run and rollback not tested |
| Metrics, JSON logs, dashboard, alerts | Done |
| Token login, ownership checks, admin role | Done, tested |
| Load test (50 users) | Baseline only; no tuning or retest |
| Rate limiting / WAF, scraping test | Not completed |
| Row Level Security, dependency and image scans, security alerts | Not done |

## Setup
1. `cp .env.example .env` and set `POSTGRES_PASSWORD` and `GRAFANA_PASSWORD`.
2. `docker compose up -d --build`
   (database scripts run automatically on an empty volume).
3. Create a login token: `docker compose exec api python issue_token.py alice@example.test`
4. Open http://localhost:8000, paste the token and click **Generate Video**.

Grafana: http://localhost:3000/d/studio (user `admin`). Prometheus: http://localhost:9090

## Documents
- [Architecture](docs/ARCHITECTURE.md)
- [Security assessment and findings](docs/SECURITY.md)
- [Test report](docs/TEST_REPORT.md)
- [Incident postmortem](docs/POSTMORTEM.md)
- [Runbooks and known limitations](docs/RUNBOOK.md)
- [AI usage](AI_USAGE.md)
- Screenshots: `docs/evidence/`