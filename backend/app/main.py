from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import chat, health, sources, standards
from app.config import get_settings
from app.database.database import init_db
from app.database.seed import seed_demo_data


def create_app() -> FastAPI:
    settings = get_settings()
    if settings.demo_mode:
        seed_demo_data()
    else:
        init_db()

    app = FastAPI(
        title="BIS SmartAssist API",
        description="Evidence-backed assistant for Indian Standards and BIS services.",
        version="0.1.0",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[settings.frontend_url, "http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health.router, prefix="/api", tags=["health"])
    app.include_router(chat.router, prefix="/api", tags=["chat"])
    app.include_router(standards.router, prefix="/api", tags=["standards"])
    app.include_router(sources.router, prefix="/api", tags=["sources"])
    return app


app = create_app()
