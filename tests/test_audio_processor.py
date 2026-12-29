"""Tests for audio processor."""

import numpy as np
import pytest

from app.services.audio_processor import AudioProcessor


def test_validate_audio_empty():
    """Test validation of empty audio."""
    audio = np.array([], dtype=np.float32)
    
    with pytest.raises(ValueError, match="Audio is empty"):
        AudioProcessor.validate_audio(audio, max_duration=600)


def test_validate_audio_too_long():
    """Test validation of audio exceeding max duration."""
    # 10 minutes at 16kHz = 9,600,000 samples
    audio = np.zeros(9_600_000, dtype=np.float32)
    
    with pytest.raises(ValueError, match="exceeds maximum"):
        AudioProcessor.validate_audio(audio, max_duration=60)  # 1 minute max


def test_validate_audio_valid():
    """Test validation of valid audio."""
    # 5 seconds at 16kHz
    audio = np.zeros(80_000, dtype=np.float32)
    
    # Should not raise
    AudioProcessor.validate_audio(audio, max_duration=600)


def test_normalize_audio_in_range():
    """Test normalization when audio is already in range."""
    audio = np.array([0.5, -0.3, 0.8, -0.9], dtype=np.float32)
    normalized = AudioProcessor.normalize_audio(audio)
    
    # Should be unchanged
    np.testing.assert_array_equal(normalized, audio)


def test_normalize_audio_out_of_range():
    """Test normalization when audio exceeds range."""
    audio = np.array([2.0, -1.5, 3.0, -4.0], dtype=np.float32)
    normalized = AudioProcessor.normalize_audio(audio)
    
    # Should be normalized to [-1, 1]
    assert normalized.max() <= 1.0
    assert normalized.min() >= -1.0
    assert np.abs(normalized).max() == 1.0  # At least one value at boundary
