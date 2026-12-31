# Test report

## Reliability tests
| Test | Result |
|---|---|
| Same idempotency key sent twice | Same job, one credit taken |
| Job forced to fail (`FAIL_RATE=1`) | `failed`, `released`, credit returned |
| Running job aged 20 minutes | Sweeper set `failed`, `released`; no later charge |
| Worker stopped | `WorkerDown` fired |
| Frontend pointed at `localhost` | `FrontendBroken` fired |

`ApiDown`, `JobFailures` and `QueueBacklog` are configured; their firing is not evidenced here.

## Load test (baseline)
- Script: `load/test.js`, data: `load/seed.sql`
- Tool: k6 0.55.0 in the same Compose network
- Load: 50 virtual users, one `POST /api/generate` each
- Environment: Docker Compose on a Windows laptop (CPU: ____, RAM: ____); 1 API process; worker concurrency 4

| Metric | Measured |
|---|---|
| Requests accepted | 50 of 50 |
| Failed | 0% |
| Throughput | about 40.7 requests/s (burst lasting 1.2 s) |
| Response time avg / p95 / max | 1.21 s / 1.22 s / 1.22 s |

**Queue behaviour:** jobs arrive much faster than they finish. With 4 slots and 30–90 s jobs, 50 jobs would take roughly 12–13 minutes. This is a calculation, not a measurement.

**Expected bottleneck (not yet proven):** worker concurrency. The API opens a new database connection per request, which may add to response time.

**Not done:** tuning and an after-fix run, so there are no before/after results.

## Security testing
See [SECURITY.md](SECURITY.md). No scraping or edge tests were completed.