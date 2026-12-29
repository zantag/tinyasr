"""Pydantic models for API requests and responses."""

from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field


class ResponseFormat(str, Enum):
    """Response format options."""
    JSON = "json"
    TEXT = "text"
    SRT = "srt"
    VTT = "vtt"
    VERBOSE_JSON = "verbose_json"


class TranscriptionWord(BaseModel):
    """Word in transcription with timestamps."""
    text: str
    start: float
    end: float


class TranscriptionSegment(BaseModel):
    """Segment of transcription."""
    id: int
    start: float
    end: float
    text: str


class TranscriptionResponse(BaseModel):
    """OpenAI-compatible transcription response."""
    text: str
    language: Optional[str] = None
    duration: Optional[float] = None
    words: Optional[List[TranscriptionWord]] = None
    segments: Optional[List[TranscriptionSegment]] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    supported_languages: List[str]


class ErrorResponse(BaseModel):
    """Error response."""
    error: str
    detail: Optional[str] = None
