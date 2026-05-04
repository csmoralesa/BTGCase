import json
import logging
from collections import defaultdict, deque
from time import monotonic

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.domains.books.routes import router as books_router
from app.domains.loans.routes import router as loans_router
from app.domains.notifications.routes import router as notifications_router
from app.domains.observability.routes import router as observability_router
from app.domains.reports.routes import router as reports_router
from app.domains.reservations.routes import router as reservations_router
from app.domains.users.routes import router as users_router
from app.infrastructure.metrics import metrics_registry

app = FastAPI(
    title="Digital Library API",
    version="1.0.0",
    description="Clean architecture FastAPI service for users, books, and library loans.",
)

logger = logging.getLogger("digital_library")
logging.basicConfig(level=logging.INFO)
rate_limit_window_seconds = 60
rate_limit_max_requests = 120
rate_limit_buckets: dict[str, deque[float]] = defaultdict(deque)


@app.middleware("http")
async def rate_limit_and_observe(request, call_next):
    client_host = request.client.host if request.client else "unknown"
    now = monotonic()
    bucket = rate_limit_buckets[client_host]
    while bucket and now - bucket[0] > rate_limit_window_seconds:
        bucket.popleft()
    if len(bucket) >= rate_limit_max_requests:
        metrics_registry.record_response(429)
        return JSONResponse(
            status_code=429,
            content={"detail": "Too many requests"},
            headers={"Retry-After": str(rate_limit_window_seconds)},
        )
    bucket.append(now)

    response = await call_next(request)
    metrics_registry.record_response(response.status_code)
    logger.info(
        json.dumps(
            {
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "client": client_host,
            }
        )
    )
    return response


app.include_router(observability_router)
app.include_router(users_router)
app.include_router(books_router)
app.include_router(loans_router)
app.include_router(reservations_router)
app.include_router(notifications_router)
app.include_router(reports_router)
app.mount("/app", StaticFiles(directory="app/static", html=True), name="frontend")
