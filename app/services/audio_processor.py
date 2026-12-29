"""Audio processing utilities using PyAV."""

import logging
from pathlib import Path
from typing import Optional, Tuple

import av
import numpy as np

logger = logging.getLogger(__name__)


class AudioProcessor:
    """Process audio/video files and convert to format needed by TinyASR."""
    
    TARGET_SAMPLE_RATE = 16000
    TARGET_CHANNELS = 1
    
    @staticmethod
    def load_audio(file_path: Path, max_duration: Optional[float] = None) -> Tuple[np.ndarray, float]:
        """
        Load audio from file and convert to mono 16kHz float32.
        
        Args:
            file_path: Path to audio/video file
            max_duration: Maximum duration in seconds (None = no limit)
        
        Returns:
            (audio_data, duration) where audio_data is float32 numpy array
        """
        try:
            container = av.open(str(file_path))
            
            # Find audio stream
            audio_stream = None
            for stream in container.streams:
                if stream.type == 'audio':
                    audio_stream = stream
                    break
            
            if audio_stream is None:
                raise ValueError("No audio stream found in file")
            
            # Resample configuration
            resampler = av.AudioResampler(
                format='flt',
                layout='mono',
                rate=AudioProcessor.TARGET_SAMPLE_RATE
            )
            
            audio_data = []
            total_samples = 0
            max_samples = None
            
            if max_duration:
                max_samples = int(max_duration * AudioProcessor.TARGET_SAMPLE_RATE)
            
            # Decode and resample
            for frame in container.decode(audio=0):
                try:
                    # Resample frame
                    resampled_frames = resampler.resample(frame)
                    
                    for resampled_frame in resampled_frames:
                        # Convert to numpy array
                        array = resampled_frame.to_ndarray()[0]  # mono channel
                        
                        if max_samples and total_samples + len(array) > max_samples:
                            # Trim to max duration
                            remaining = max_samples - total_samples
                            array = array[:remaining]
                            audio_data.append(array)
                            total_samples += len(array)
                            break
                        
                        audio_data.append(array)
                        total_samples += len(array)
                
                except Exception as e:
                    logger.warning(f"Error processing frame: {e}")
                    continue
                
                if max_samples and total_samples >= max_samples:
                    break
            
            container.close()
            
            if not audio_data:
                raise ValueError("No audio data could be extracted")
            
            # Concatenate all chunks
            audio_array = np.concatenate(audio_data).astype(np.float32)
            duration = len(audio_array) / AudioProcessor.TARGET_SAMPLE_RATE
            
            logger.info(
                f"Loaded audio: {len(audio_array)} samples "
                f"({duration:.2f}s) at {AudioProcessor.TARGET_SAMPLE_RATE}Hz"
            )
            
            return audio_array, duration
        
        except Exception as e:
            logger.error(f"Failed to load audio from {file_path}: {e}")
            raise
    
    @staticmethod
    def validate_audio(audio: np.ndarray, max_duration: float) -> None:
        """
        Validate audio array.
        
        Args:
            audio: Audio numpy array
            max_duration: Maximum allowed duration in seconds
        
        Raises:
            ValueError: If audio is invalid
        """
        if len(audio) == 0:
            raise ValueError("Audio is empty")
        
        duration = len(audio) / AudioProcessor.TARGET_SAMPLE_RATE
        if duration > max_duration:
            raise ValueError(
                f"Audio duration ({duration:.1f}s) exceeds maximum ({max_duration}s)"
            )
        
        # Check for valid range (should be roughly [-1, 1])
        if np.abs(audio).max() > 10.0:
            logger.warning(f"Audio values out of expected range: max={np.abs(audio).max()}")
    
    @staticmethod
    def normalize_audio(audio: np.ndarray) -> np.ndarray:
        """
        Normalize audio to [-1, 1] range if needed.
        
        Args:
            audio: Audio numpy array
        
        Returns:
            Normalized audio
        """
        max_val = np.abs(audio).max()
        if max_val > 1.0:
            logger.info(f"Normalizing audio (max value: {max_val})")
            return audio / max_val
        return audio
