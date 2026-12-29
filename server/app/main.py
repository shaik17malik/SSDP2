from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware

from app.core.config import settings
from app.core.database import close_db, connect_db, db_manager
from app.core.errors import (
    AppError,
    app_error_handler,
    error_envelope,
    http_exception_handler,
    validation_exception_handler,
)
from app.core.rate_limit import limiter
from app.routers import (
    admin,
    ai_lab,
    assessments,
    auth,
    faculty,
    homework,
    institutes,
    modules,
    notifications,
    progress,
)
from app.utils.serializers import success_response
from scripts.seed import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await connect_db()
    await seed_database(force_if_empty=True)
    yield
    await close_db()


app = FastAPI(
    title="Student Skill Development Platform (SSDP) API",
    description="Placement readiness platform for Quantitative Aptitude, Logical Reasoning, Verbal Ability, Homework, and Independent Assessments.",
    version="2.0.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_middleware(SlowAPIMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


app.add_exception_handler(AppError, app_error_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)


@app.exception_handler(RateLimitExceeded)
async def rate_limit_handler(_request: Request, exc: RateLimitExceeded):
    from fastapi.responses import JSONResponse

    return JSONResponse(
        status_code=429,
        content=error_envelope("RATE_LIMIT_EXCEEDED", f"Rate limit exceeded: {exc.detail}"),
    )


@app.get("/api/health", tags=["Health"])
async def health_check():
    return success_response(
        {
            "status": "healthy",
            "platform": "SSDP",
            "environment": settings.APP_ENV,
            "database_mode": "mongomock-motor" if db_manager.using_mock else "mongodb",
        }
    )


app.mount("/uploads", StaticFiles(directory=str(settings.upload_path)), name="uploads")

app.include_router(auth.router, prefix="/api")
app.include_router(institutes.router, prefix="/api")
app.include_router(modules.router, prefix="/api")
app.include_router(homework.router, prefix="/api")
app.include_router(assessments.router, prefix="/api")
app.include_router(ai_lab.router, prefix="/api")
app.include_router(progress.router, prefix="/api")
app.include_router(faculty.router, prefix="/api")
app.include_router(admin.router, prefix="/api")
app.include_router(notifications.router, prefix="/api")
