"""FastAPI application factory and initial versioned endpoints."""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from diee import __version__
from diee.config import Settings, get_settings
from diee.logging_config import configure_logging
from diee.storage.sqlite_jobs import SQLiteJobRepository


def create_app(settings: Settings | None = None) -> FastAPI:
    app_settings = settings or get_settings()
    configure_logging(app_settings.log_level)
    repository = SQLiteJobRepository(app_settings.database_path)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        repository.initialize()
        yield

    app = FastAPI(
        title=app_settings.app_name,
        version=__version__,
        description="Local-first document extraction engine API.",
        docs_url="/docs" if app_settings.environment != "production" else None,
        redoc_url=None,
        lifespan=lifespan,
    )
    app.state.settings = app_settings
    app.state.job_repository = repository

    @app.get(f"{app_settings.api_prefix}/health", tags=["system"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "diee", "version": __version__}

    @app.get(f"{app_settings.api_prefix}/capabilities", tags=["system"])
    def capabilities() -> dict[str, object]:
        return {
            "api_version": "v1",
            "supported_formats": [],
            "extraction_engines": [],
            "model_inference_ready": False,
            "status": "foundation_only",
            "note": "Upload and extraction are intentionally unavailable until safe ingestion "
            "and extraction adapters are implemented.",
        }

    return app


app = create_app()
