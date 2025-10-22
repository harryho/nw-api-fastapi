from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_fastapi_instrumentator import Instrumentator
from starlette.middleware.base import BaseHTTPMiddleware

from app.api.router import api_router
from app.core.correlation import CorrelationIdMiddleware
from app.core.logging import configure_logging
from app.core.settings import settings

configure_logging()

app = FastAPI(
    title=settings.project_name,
    version="1.0.0",
    openapi_url="/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allow_origins,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_credentials=True,
)
app.add_middleware(BaseHTTPMiddleware, dispatch=CorrelationIdMiddleware())

app.include_router(api_router)


if settings.metrics_enabled:
    Instrumentator().instrument(app).expose(app)


@app.get("/health", tags=["Health"], summary="Liveness check")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/readiness", tags=["Health"], summary="Readiness check")
async def readiness() -> dict[str, str]:
    return {"status": "ready"}
