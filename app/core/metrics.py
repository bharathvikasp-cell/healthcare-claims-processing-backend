from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response

REQUEST_COUNT = Counter("claims_api_requests_total", "Total API requests", ["method", "path", "status"])
REQUEST_LATENCY = Histogram("claims_api_request_latency_seconds", "API request latency", ["method", "path"])
CLAIMS_PROCESSED = Counter("claims_processed_total", "Claims processed", ["outcome"])
EXCEPTION_QUEUE_DEPTH = Gauge("claims_exception_queue_depth", "Open claim exceptions")
CELERY_TASKS = Counter("claims_celery_tasks_total", "Celery task executions", ["task", "status"])

def metrics_response() -> Response:
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)
