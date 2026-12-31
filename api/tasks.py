import os
import random
import time

import psycopg
from celery import Celery
from obs import log

app = Celery("tasks", broker="redis://redis:6379/0")
app.conf.update(
    task_acks_late=True,               # acknowledge after finishing
    task_reject_on_worker_lost=True,   # requeue if a child process dies
    broker_transport_options={"visibility_timeout": 300},
)

app.conf.worker_prefetch_multiplier = 1   # don't hoard waiting tasks
app.conf.beat_schedule = {"sweep": {"task": "tasks.sweep", "schedule": 15.0}}

def db():
    return psycopg.connect(
        host="db",
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
        autocommit=True,
    )

def settle(job_id, success):
    """Capture or release the credit, only once."""
    with db() as conn, conn.transaction():
        cur = conn.execute(
            "UPDATE credit_reservations SET status = %s "
            "WHERE job_id = %s AND status = 'reserved'",
            ("captured" if success else "released", job_id),
        )
        if cur.rowcount == 0:
            return  # already settled
        user_id = conn.execute(
            "UPDATE jobs SET status = %s, updated_at = now() "
            "WHERE id = %s RETURNING user_id",
            ("succeeded" if success else "failed", job_id),
        ).fetchone()[0]
        if not success:
            conn.execute("UPDATE users SET credits = credits + 1 WHERE id = %s",
                         (user_id,))
        log("job_settled", job_id=job_id, success=success)

@app.task(name="tasks.generate", bind=True, max_retries=3)
def generate(self, job_id):
    with db() as conn:
        row = conn.execute(
            "UPDATE jobs SET status = 'running', updated_at = now() "
            "WHERE id = %s AND status IN ('queued', 'running') RETURNING id",
            (job_id,),
        ).fetchone()
    if row is None:
        return  # already finished

    try:
        time.sleep(random.randint(30, 90))  # pretend to make a video
        if random.random() < float(os.getenv("FAIL_RATE", "0")):
            raise RuntimeError("simulated generation failure")
    except Exception as exc:
        if self.request.retries >= self.max_retries:
            settle(job_id, success=False)
            return
        raise self.retry(exc=exc, countdown=5 * 2 ** self.request.retries)

    settle(job_id, success=True)

@app.task(name="tasks.sweep")
def sweep():
    """Refund jobs that are stuck."""
    with db() as conn:
        rows = conn.execute(
            "SELECT id FROM jobs WHERE "
            "(status = 'running' AND updated_at < now() - interval '10 minutes') OR "
            "(status = 'queued' AND updated_at < now() - interval '30 minutes')"
        ).fetchall()
    for (job_id,) in rows:
        settle(job_id, success=False)