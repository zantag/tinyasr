"""API routes for TinyASR WebService."""

from fastapi import APIRouter

from app.api.transcription import router as transcription_router

router = APIRouter()

# Include transcription endpoints
router.include_router(transcription_router, tags=["transcription"])
