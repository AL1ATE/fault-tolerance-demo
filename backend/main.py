import os
import time
from fastapi import FastAPI, Response
from prometheus_client import Gauge, Counter
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI(title="Fault Tolerance Demo")

is_healthy = True

app_health_status = Gauge(
    "app_health_status",
    "Application health status: 1 = healthy, 0 = unhealthy"
)

app_crash_total = Counter(
    "app_crash_total",
    "Total number of simulated crashes"
)


@app.on_event("startup")
def startup():
    app_health_status.set(1)


@app.get("/")
def index():
    return {
        "message": "Backend service is running",
        "status": "ok"
    }


@app.get("/health")
def health(response: Response):
    if is_healthy:
        app_health_status.set(1)
        return {
            "status": "healthy"
        }

    app_health_status.set(0)
    response.status_code = 500
    return {
        "status": "unhealthy"
    }


@app.get("/fail")
def fail():
    global is_healthy
    is_healthy = False
    app_health_status.set(0)

    return {
        "message": "Service became unhealthy",
        "status": "unhealthy"
    }


@app.get("/recover")
def recover():
    global is_healthy
    is_healthy = True
    app_health_status.set(1)

    return {
        "message": "Service recovered manually",
        "status": "healthy"
    }


@app.get("/crash")
def crash():
    app_crash_total.inc()
    app_health_status.set(0)

    time.sleep(1)

    os._exit(1)


Instrumentator().instrument(app).expose(app)