import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.db.database import Base, engine
from app.db import models  # noqa: F401 - ensure models are registered
from app.api import (
    routes_auth,
    routes_profile,
    routes_company,
    routes_plan,
    routes_interview,
    routes_report,
    routes_gap,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger(__name__)

settings = get_settings()

app = FastAPI(
    title="PlaceMentor API",
    description="AI-powered Campus Placement & Skill-Gap Mentor",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        settings.next_public_api_url,
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables ensured")
    # Initialize Chroma lazily-safe
    try:
        from app.db.chroma_client import get_company_collection

        get_company_collection()
        logger.info("ChromaDB collection ready")
    except Exception as e:
        logger.warning("ChromaDB init skipped/failed: %s", e)


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "placementor-api",
        "env": settings.app_env,
    }


app.include_router(routes_auth.router)
app.include_router(routes_profile.router)
app.include_router(routes_company.router)
app.include_router(routes_gap.router)
app.include_router(routes_plan.router)
app.include_router(routes_plan.quiz_router)
app.include_router(routes_interview.router)
app.include_router(routes_report.router)
app.include_router(routes_report.chat_router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
