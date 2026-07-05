from fastapi import FastAPI, Request
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
from fastapi.responses import Response
from collections import deque
from time import time
from uuid import uuid4

EMAIL = "24f3004361@ds.study.iitm.ac.in"

app = FastAPI()

startup_time = time()

# Must be named exactly as required
http_requests_total = Counter(
    "http_requests_total",
    "Total HTTP requests"
)

logs = deque(maxlen=1000)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    request_id = str(uuid4())

    response = await call_next(request)

    http_requests_total.inc()

    logs.append({
        "level": "INFO",
        "ts": time(),
        "path": request.url.path,
        "request_id": request_id
    })

    return response


@app.get("/work")
def work(n: int = 1):
    total = 0

    for i in range(n):
        total += i

    return {
        "email": EMAIL,
        "done": n
    }


@app.get("/healthz")
def healthz():
    return {
        "status": "ok",
        "uptime_s": time() - startup_time
    }


@app.get("/logs/tail")
def logs_tail(limit: int = 10):
    return list(logs)[-limit:]


@app.get("/metrics")
def metrics():
    return Response(
        generate_latest(),
        media_type=CONTENT_TYPE_LATEST
    )