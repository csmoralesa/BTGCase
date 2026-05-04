from fastapi import APIRouter

from app.domains.observability.schemas import HealthResponse, MetricsResponse
from app.infrastructure.metrics import metrics_registry


router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["Health"])
def health_check() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/metrics", response_model=MetricsResponse, tags=["Observability"])
def get_metrics() -> MetricsResponse:
    return MetricsResponse(**metrics_registry.snapshot())
