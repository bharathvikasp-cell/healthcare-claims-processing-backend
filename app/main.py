from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.logging import configure_logging
from app.core.metrics import metrics_response
from app.middleware import RequestContextMiddleware

configure_logging()

app = FastAPI(
    title="Healthcare Claims Processing Backend",
    version="1.0.0",
    description="Production-style FastAPI backend for healthcare claims intake, validation, adjudication, appeals, payments, exception queues, and audit controls.",
    contact={"name": "Bharat Vikas Perumalla", "url": "https://github.com/bharathvikasp-cell"},
)
app.add_middleware(RequestContextMiddleware)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(api_router)

@app.get("/metrics", include_in_schema=False)
def metrics():
    return metrics_response()
