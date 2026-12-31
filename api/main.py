import hashlib
import os
from uuid import UUID

import psycopg
from celery import Celery
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.staticfiles import StaticFiles

from credits import NoCredits, reserve
from obs import log, setup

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

def current_user(authorization: str = Header("")):
    token = authorization.removeprefix("Bearer ")
    digest = hashlib.sha256(token.encode()).hexdigest()
    with db() as conn:
        row = conn.execute("SELECT id, role FROM users WHERE token_hash = %s",
                           (digest,)).fetchone()
    if row is None:
        raise HTTPException(401, "Not logged in")
    return row  # (id, role)

@app.post("/api/generate", status_code=202)
def generate(user=Depends(current_user),
             idempotency_key: str = Header(min_length=1, max_length=100)):
    try:
        with db() as conn:
            job_id, is_new = reserve(conn, user[0], idempotency_key)
    except NoCredits:
        raise HTTPException(402, "Insufficient credits")
    if is_new:
        queue.send_task("tasks.generate", args=[str(job_id)])
    log("job_created", job_id=job_id, is_new=is_new)
    return {"job_id": job_id}

@app.get("/api/jobs/{job_id}")
def get_job(job_id: UUID, user=Depends(current_user)):
    with db() as conn:
        row = conn.execute("SELECT status FROM jobs WHERE id = %s AND user_id = %s",
                           (job_id, user[0])).fetchone()
    if row is None:
        raise HTTPException(404, "Job not found")
    return {"job_id": job_id, "status": row[0]}

@app.get("/api/admin/jobs")
def admin_jobs(user=Depends(current_user)):
    if user[1] != "admin":
        raise HTTPException(403, "Admins only")
    with db() as conn:
        rows = conn.execute("SELECT id, user_id, status FROM jobs "
                            "ORDER BY created_at DESC LIMIT 50").fetchall()
    return [{"job_id": r[0], "user_id": r[1], "status": r[2]} for r in rows]

@app.get("/api/health")
def health():
    return {"ok": True}

app.mount("/", StaticFiles(directory="static", html=True))  # keep last