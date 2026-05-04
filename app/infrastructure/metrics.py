from collections import Counter
from time import monotonic


class MetricsRegistry:
    def __init__(self) -> None:
        self.started_at = monotonic()
        self.request_count = 0
        self.response_statuses: Counter[int] = Counter()

    def record_response(self, status_code: int) -> None:
        self.request_count += 1
        self.response_statuses[status_code] += 1

    def snapshot(self) -> dict:
        return {
            "uptime_seconds": round(monotonic() - self.started_at, 3),
            "request_count": self.request_count,
            "responses_by_status": dict(self.response_statuses),
        }


metrics_registry = MetricsRegistry()
