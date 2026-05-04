from pydantic import BaseModel


class MetricsResponse(BaseModel):
    uptime_seconds: float
    request_count: int
    responses_by_status: dict[int, int]


class HealthResponse(BaseModel):
    status: str
    version: str = "1.0.0"
