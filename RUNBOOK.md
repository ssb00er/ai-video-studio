# Runbooks

## Deploy
1. Note the current commit: `git rev-parse --short HEAD`
2. `git pull`
3. `docker compose up -d --build`
4. Check `docker compose ps`, http://localhost:8000/api/health and one test generation.

## Rollback (not yet tested)
1. `git checkout <previous-commit>`
2. `docker compose up -d --build`
3. Repeat the deploy checks.

Database changes are not rolled back automatically.

## Configuration
Set in `.env`: `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `GRAFANA_PASSWORD`, `FAIL_RATE` (testing only, keep 0).

## Alerts
| Alert | First action |
|---|---|
| ApiDown | `docker compose logs api` |
| WorkerDown | Check worker logs, then `docker compose start worker` |
| JobFailures | Search worker logs for the job ID |
| QueueBacklog | Check the worker; consider more concurrency |
| FrontendBroken | Check `config.js`; roll back |

## Security incident response
1. **Triage:** what is affected, is it still happening, how severe. Name one lead.
2. **Contain:** block the route or stop the service; replace exposed tokens and passwords.
3. **Preserve evidence:** save `docker compose logs --no-color` and a database dump before changing data.
4. **Remediate:** fix the cause and review the change.
5. **Recover:** redeploy, retest, reconcile credits, monitor closely.
6. **Communicate:** tell stakeholders and affected users what is known, and follow with a postmortem.

## Known limitations
- Runs locally only; no HTTPS, edge layer or public deployment.
- Alerts show in Prometheus but send no notification.
- No security alerts (auth failures, traffic spikes).
- The sweeper runs inside the single worker.
- A job saved but never queued is refunded after 30 minutes, not retried.
- A long queue can push waiting jobs past 30 minutes, which refunds them.
- Tokens do not expire.
- No automated test suite.
- Clean-clone setup and rollback are untested.