"""Transcription API endpoints."""

import logging
import tempfile
from pathlib import Path
from typing import Optional

import aiofiles
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import PlainTextResponse

from app.core.config import settings
from app.models.schemas import ResponseFormat, TranscriptionResponse
from app.services.audio_processor import AudioProcessor
from app.services.subtitle_generator import SubtitleGenerator

logger = logging.getLogger(__name__)

router = APIRouter()


# Placeholder for TinyASR service (will be initialized at startup)
tinyasr_service = None


def set_tinyasr_service(service):
    """Set the TinyASR service instance."""
    global tinyasr_service
    tinyasr_service = service


@router.post("/v1/audio/transcriptions")
async def create_transcription(
    file: UploadFile = File(..., description="Audio or video file to transcribe"),
    model: str = Form("whisper-1", description="Model to use (ignored, using TinyASR)"),
    language: Optional[str] = Form(None, description="Language code (auto-detect if not specified)"),
    response_format: ResponseFormat = Form(ResponseFormat.JSON, description="Response format"),
    temperature: Optional[float] = Form(None, description="Sampling temperature (ignored)"),
    timestamp_granularities: Optional[str] = Form(None, description="Timestamp granularities (ignored)"),
):
    """
    Transcribe audio or video file.
    
    OpenAI-compatible endpoint for automatic speech recognition.
    Supports auto-detect or specified language, multiple output formats.
    """
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")
    
    temp_path = None
    
    try:
        # Save uploaded file to temporary location
        temp_path = Path(tempfile.mktemp(suffix=Path(file.filename).suffix))
        
        async with aiofiles.open(temp_path, 'wb') as f:
            content = await file.read()
            await f.write(content)
        
        logger.info(f"Processing file: {file.filename} ({len(content)} bytes)")
        
        # Load and process audio
        audio_processor = AudioProcessor()
        audio, duration = audio_processor.load_audio(
            temp_path,
            max_duration=settings.max_audio_duration
        )
        
        audio_processor.validate_audio(audio, settings.max_audio_duration)
        audio = audio_processor.normalize_audio(audio)
        
        # Detect or use specified language
        if language is None and settings.enable_language_detection:
            # TODO: Implement language detection with TinyLID
            # For now, use default language
            detected_lang = settings.default_language
            logger.info(f"Language detection not yet implemented, using default: {detected_lang}")
            language = detected_lang
        elif language is None:
            language = settings.default_language
        
        logger.info(f"Transcribing audio (language: {language}, duration: {duration:.2f}s)")
        
        # TODO: Transcribe with TinyASR
        # For now, return a placeholder response
        # words = tinyasr_service.transcribe(audio, language)
        
        # Placeholder response
        words = [
            {"text": "This", "start": 0.0, "end": 0.3},
            {"text": "is", "start": 0.3, "end": 0.5},
            {"text": "a", "start": 0.5, "end": 0.6},
            {"text": "placeholder", "start": 0.6, "end": 1.2},
            {"text": "transcription.", "start": 1.2, "end": 1.8},
        ]
        
        # Generate subtitles
        subtitle_gen = SubtitleGenerator()
        segments = subtitle_gen.generate_segments(words)
        
        # Format response based on requested format
        if response_format == ResponseFormat.SRT:
            srt_content = subtitle_gen.to_srt(segments)
            return PlainTextResponse(content=srt_content, media_type="text/plain")
        
        elif response_format == ResponseFormat.VTT:
            vtt_content = subtitle_gen.to_vtt(segments)
            return PlainTextResponse(content=vtt_content, media_type="text/vtt")
        
        elif response_format == ResponseFormat.TEXT:
            text = subtitle_gen.to_text(segments)
            return PlainTextResponse(content=text, media_type="text/plain")
        
        else:  # JSON or VERBOSE_JSON
            text = subtitle_gen.to_text(segments)
            
            response = TranscriptionResponse(
                text=text,
                language=language,
                duration=duration
            )
            
            if response_format == ResponseFormat.VERBOSE_JSON:
                # Include words and segments
                response.words = words
                response.segments = [
                    {
                        "id": seg.index,
                        "start": seg.start,
                        "end": seg.end,
                        "text": seg.text
                    }
                    for seg in segments
                ]
            
            return response
    
    except ValueError as e:
        logger.error(f"Validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    
    except Exception as e:
        logger.error(f"Transcription error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")
    
    finally:
        # Cleanup temporary file
        if temp_path and temp_path.exists():
            try:
                temp_path.unlink()
            except Exception as e:
                logger.warning(f"Failed to delete temporary file: {e}")
