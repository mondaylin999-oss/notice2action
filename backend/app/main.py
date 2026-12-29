from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from app.api import actions, analysis, auth, chat, dashboard, deadlines, documents, eligibility, export, samples
from app.core.config import get_settings
from app.database.base import Base
from app.database.session import engine
from app.models import entities  # noqa: F401

settings = get_settings()
limiter = Limiter(key_func=get_remote_address, default_limits=[f"{settings.rate_limit_per_minute}/minute"])


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="NOTICE2ACTION API",
    description="Turn complicated documents into clear actions.",
    version="1.0.0",
    lifespan=lifespan,
)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def unhandled_error(_request: Request, exc: Exception):
    if isinstance(exc, HTTPException):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
    return JSONResponse(status_code=500, content={"detail": "An unexpected error occurred"})


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "app": settings.app_name,
        "analysis_mode": settings.analysis_mode,
        "demo_mode": not settings.live_ai_enabled,
    }


app.include_router(auth.router)
app.include_router(auth.profile_router)
app.include_router(documents.router)
app.include_router(analysis.router)
app.include_router(actions.router)
app.include_router(deadlines.router)
app.include_router(chat.router)
app.include_router(eligibility.router)
app.include_router(export.router)
app.include_router(dashboard.router)
app.include_router(dashboard.notifications_router)
app.include_router(samples.router)
