Not exposed to the host yet: Neither service has a ports: mapping, so they are only reachable over the Compose internal network (good for security; add ports: only if you need local GUI/DBeaver/psql access from Windows).

Healthcheck env vars: If POSTGRES_USER or POSTGRES_DB isn't set in .env, pg_isready can fail even if the container started.

No depends_on yet: Once you add an API or Celery/worker service, wire it up with depends_on: { db: { condition: service_healthy }, redis: { condition: service_healthy } }


Failed jobs are refunded after 3 retries. A sweeper refunds jobs running over 10 minutes or queued over 30. Limitations: the scheduler runs inside the single worker, and a job saved but never queued is refunded, not retried.