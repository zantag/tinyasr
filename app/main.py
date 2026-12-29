"""Main FastAPI application."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import settings, setup_logging

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    setup_logging()
    logger.info("Starting TinyASR WebService v%s", settings.api_version)
    logger.info("Model path: %s", settings.model_path)
    logger.info("Library path: %s", settings.library_path)
    logger.info("Supported languages: %s", ", ".join(settings.supported_languages))
    
    # Validate that model path exists
    if not settings.model_path.exists():
        logger.warning("Model path does not exist: %s", settings.model_path)
        logger.info("Models will need to be downloaded or mounted")
    
    yield
    
    # Shutdown
    logger.info("Shutting down TinyASR WebService")


app = FastAPI(
    title=settings.api_title,
    description=settings.api_description,
    version=settings.api_version,
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": settings.api_version,
        "supported_languages": settings.supported_languages,
    }


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.api_title,
        "version": settings.api_version,
        "description": settings.api_description,
        "docs_url": "/docs",
        "health_check": "/health",
        "transcription_endpoint": "/v1/audio/transcriptions",
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        log_level=settings.log_level.lower(),
        reload=False,
    )
