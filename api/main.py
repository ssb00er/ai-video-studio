import os
from uuid import UUID

import psycopg
from celery import Celery
from fastapi import FastAPI, Header, HTTPException
from obs import log, setup
from credits import NoCredits, reserve
from fastapi.staticfiles import StaticFiles

app = FastAPI()
queue = Celery(broker="redis://redis:6379/0")

def db():
    return psycopg.connect(
        host="db",
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        dbname=os.environ["POSTGRES_DB"],
        autocommit=True,
    )
setup(app, queue, db)
# TEMPORARY: trusting X-User-Id is insecure. Real login replaces it in the security step.

@app.post("/api/generate", status_code=202)
def generate(x_user_id: UUID = Header(),
             idempotency_key: str = Header(min_length=1, max_length=100)):
    try:
        with db() as conn:
            job_id, is_new = reserve(conn, x_user_id, idempotency_key)
    except NoCredits:
        raise HTTPException(402, "Insufficient credits")
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(401, "Unknown user")
    if is_new:
        queue.send_task("tasks.generate", args=[str(job_id)])
    log("job_created", job_id=job_id, is_new=is_new)
    return {"job_id": job_id}

@app.get("/api/jobs/{job_id}")
def get_job(job_id: UUID, x_user_id: UUID = Header()):
    with db() as conn:
        row = conn.execute(
            "SELECT status FROM jobs WHERE id = %s AND user_id = %s",
            (job_id, x_user_id),
        ).fetchone()
    if row is None:
        raise HTTPException(404, "Job not found")
    return {"job_id": job_id, "status": row[0]}

@app.get("/api/health")
def health():
    return {"ok": True}

app.mount("/", StaticFiles(directory="static", html=True))