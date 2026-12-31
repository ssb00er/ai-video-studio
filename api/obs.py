import json, sys, time, uuid
from contextvars import ContextVar

import redis
from fastapi import Request, Response
from prometheus_client import (CONTENT_TYPE_LATEST, Counter, Gauge,
                               Histogram, generate_latest)

request_id = ContextVar("request_id", default=None)
REQUESTS = Counter("http_requests_total", "Requests", ["path", "status"])
LATENCY = Histogram("http_request_duration_seconds", "Response time", ["path"])
QUEUE = Gauge("queue_length", "Tasks waiting")
WORKER_UP = Gauge("worker_up", "1 if a worker replies")
JOBS = Gauge("jobs_by_status", "Jobs per status", ["status"])

def log(event, **fields):
    line = {"ts": time.time(), "event": event, "request_id": request_id.get(), **fields}
    print(json.dumps(line, default=str), file=sys.__stdout__, flush=True)

def setup(app, queue, db):
    broker = redis.Redis(host="redis")

    @app.middleware("http")
    async def observe(request: Request, call_next):
        rid = str(uuid.uuid4())
        request_id.set(rid)
        start, status = time.time(), 500
        try:
            response = await call_next(request)
            status = response.status_code
            response.headers["X-Request-ID"] = rid
            return response
        finally:
            route = request.scope.get("route")
            path = route.path if route else "unmatched"
            REQUESTS.labels(path, status).inc()
            LATENCY.labels(path).observe(time.time() - start)
            log("request", path=path, status=status)

    @app.get("/metrics")
    def metrics():
        QUEUE.set(broker.llen("celery"))
        WORKER_UP.set(1 if queue.control.ping(timeout=1) else 0)
        with db() as conn:
            counts = dict(conn.execute(
                "SELECT status, count(*) FROM jobs GROUP BY status").fetchall())
        for s in ("queued", "running", "succeeded", "failed"):
            JOBS.labels(s).set(counts.get(s, 0))
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)