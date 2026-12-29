"""Tests for subtitle generator."""

import pytest

from app.services.subtitle_generator import SubtitleGenerator, SubtitleSegment


def test_subtitle_segment_srt_format():
    """Test SRT formatting."""
    segment = SubtitleSegment(1, 0.0, 2.5, "Hello, world!")
    srt = segment.to_srt()
    
    assert "1\n" in srt
    assert "00:00:00,000 --> 00:00:02,500" in srt
    assert "Hello, world!" in srt


def test_subtitle_segment_vtt_format():
    """Test WebVTT formatting."""
    segment = SubtitleSegment(1, 0.0, 2.5, "Hello, world!")
    vtt = segment.to_vtt()
    
    assert "00:00:00.000 --> 00:00:02.500" in vtt
    assert "Hello, world!" in vtt


def test_generate_segments_simple():
    """Test simple segmentation."""
    words = [
        {"text": "Hello,", "start": 0.0, "end": 0.5},
        {"text": "world!", "start": 0.6, "end": 1.0},
    ]
    
    generator = SubtitleGenerator()
    segments = generator.generate_segments(words)
    
    assert len(segments) >= 1
    assert segments[0].text == "Hello, world!"


def test_generate_segments_long_pause():
    """Test segmentation on long pause."""
    words = [
        {"text": "First", "start": 0.0, "end": 0.5},
        {"text": "sentence.", "start": 0.6, "end": 1.0},
        {"text": "Second", "start": 2.0, "end": 2.5},  # Long pause
        {"text": "sentence.", "start": 2.6, "end": 3.0},
    ]
    
    generator = SubtitleGenerator()
    segments = generator.generate_segments(words)
    
    assert len(segments) >= 2


def test_generate_segments_punctuation():
    """Test segmentation on sentence endings."""
    words = [
        {"text": "First", "start": 0.0, "end": 0.5},
        {"text": "sentence.", "start": 0.6, "end": 1.0},
        {"text": "Second", "start": 1.1, "end": 1.5},
        {"text": "sentence.", "start": 1.6, "end": 2.0},
    ]
    
    generator = SubtitleGenerator()
    segments = generator.generate_segments(words)
    
    # Should split at sentence endings
    assert len(segments) == 2


def test_to_srt_multiple_segments():
    """Test SRT generation for multiple segments."""
    segments = [
        SubtitleSegment(1, 0.0, 1.5, "First segment"),
        SubtitleSegment(2, 1.5, 3.0, "Second segment"),
    ]
    
    generator = SubtitleGenerator()
    srt = generator.to_srt(segments)
    
    assert "1\n" in srt
    assert "2\n" in srt
    assert "First segment" in srt
    assert "Second segment" in srt


def test_to_vtt_has_header():
    """Test WebVTT has proper header."""
    segments = [SubtitleSegment(1, 0.0, 1.5, "Test")]
    
    generator = SubtitleGenerator()
    vtt = generator.to_vtt(segments)
    
    assert vtt.startswith("WEBVTT\n\n")


def test_to_text():
    """Test plain text generation."""
    segments = [
        SubtitleSegment(1, 0.0, 1.5, "First segment"),
        SubtitleSegment(2, 1.5, 3.0, "Second segment"),
    ]
    
    generator = SubtitleGenerator()
    text = generator.to_text(segments)
    
    assert text == "First segment Second segment"
