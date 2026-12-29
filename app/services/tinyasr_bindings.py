"""Python bindings for TinyASR C API using ctypes."""

import ctypes
import json
import logging
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np

logger = logging.getLogger(__name__)


class TinyASRError(Exception):
    """Exception raised for TinyASR errors."""
    pass


class TinyLIDModel:
    """Python wrapper for TinyLID language identification model."""
    
    def __init__(self, lib: ctypes.CDLL):
        self.lib = lib
        self.model = None
        
        # Define function signatures
        self.lib.tinylid_load.argtypes = [ctypes.POINTER(ctypes.c_uint8), ctypes.c_size_t]
        self.lib.tinylid_load.restype = ctypes.c_void_p
        
        self.lib.tinylid_free.argtypes = [ctypes.c_void_p]
        self.lib.tinylid_free.restype = None
        
        self.lib.tinylid_num_languages.argtypes = [ctypes.c_void_p]
        self.lib.tinylid_num_languages.restype = ctypes.c_uint32
        
        self.lib.tinylid_language.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        self.lib.tinylid_language.restype = ctypes.c_char_p
        
        self.lib.tinylid_detect.argtypes = [
            ctypes.c_void_p,  # model
            ctypes.POINTER(ctypes.c_float),  # audio
            ctypes.c_size_t,  # n
            ctypes.c_char_p,  # candidates
            ctypes.c_char_p,  # lang_out
            ctypes.c_size_t,  # lang_len
            ctypes.POINTER(ctypes.c_float),  # p_out
        ]
        self.lib.tinylid_detect.restype = ctypes.c_int32
        
        self.lib.tinylid_set_vad.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_uint8),
            ctypes.c_size_t
        ]
        self.lib.tinylid_set_vad.restype = ctypes.c_int32
        
        self.lib.tinylid_set_threads.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        self.lib.tinylid_set_threads.restype = None
    
    def load(self, model_data: bytes) -> None:
        """Load TinyLID model from bytes."""
        buffer = (ctypes.c_uint8 * len(model_data))(*model_data)
        self.model = self.lib.tinylid_load(buffer, len(model_data))
        
        if not self.model:
            raise TinyASRError("Failed to load TinyLID model")
        
        logger.info("TinyLID model loaded successfully")
    
    def set_vad(self, vad_data: bytes) -> None:
        """Set Silero VAD model for TinyLID."""
        if not self.model:
            raise TinyASRError("TinyLID model not loaded")
        
        buffer = (ctypes.c_uint8 * len(vad_data))(*vad_data)
        result = self.lib.tinylid_set_vad(self.model, buffer, len(vad_data))
        
        if result != 0:
            raise TinyASRError("Failed to set VAD for TinyLID")
    
    def set_threads(self, threads: int) -> None:
        """Set number of threads for TinyLID."""
        if not self.model:
            raise TinyASRError("TinyLID model not loaded")
        
        self.lib.tinylid_set_threads(self.model, threads)
    
    def detect(self, audio: np.ndarray, candidates: str = "") -> Tuple[str, float]:
        """
        Detect language from audio.
        
        Args:
            audio: Mono float32 audio at 16kHz, shape (n,)
            candidates: Comma-separated language codes, e.g. "en,de,fr" (empty = all languages)
        
        Returns:
            (language_code, probability)
        """
        if not self.model:
            raise TinyASRError("TinyLID model not loaded")
        
        if audio.dtype != np.float32:
            audio = audio.astype(np.float32)
        
        # Prepare output buffers
        lang_out = ctypes.create_string_buffer(32)
        p_out = ctypes.c_float()
        
        # Convert candidates to bytes
        candidates_bytes = candidates.encode('utf-8') if candidates else None
        
        # Call detect
        audio_ptr = audio.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        result = self.lib.tinylid_detect(
            self.model,
            audio_ptr,
            len(audio),
            candidates_bytes,
            lang_out,
            32,
            ctypes.byref(p_out)
        )
        
        if result == 1:
            lang = lang_out.value.decode('utf-8')
            return lang, p_out.value
        elif result == 0:
            logger.warning("No speech detected in audio")
            return "", 0.0
        else:
            raise TinyASRError("Failed to detect language")
    
    def __del__(self):
        if self.model:
            self.lib.tinylid_free(self.model)


class TinyASRModels:
    """Python wrapper for TinyASR models."""
    
    def __init__(self, lib: ctypes.CDLL):
        self.lib = lib
        self.models = None
        
        # Define function signatures
        self.lib.tinyasr_load_file.argtypes = [
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_char_p,
            ctypes.c_size_t
        ]
        self.lib.tinyasr_load_file.restype = ctypes.c_void_p
        
        self.lib.tinyasr_free.argtypes = [ctypes.c_void_p]
        self.lib.tinyasr_free.restype = None
        
        self.lib.tinyasr_lang_count.argtypes = [ctypes.c_void_p]
        self.lib.tinyasr_lang_count.restype = ctypes.c_uint32
        
        self.lib.tinyasr_lang.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        self.lib.tinyasr_lang.restype = ctypes.c_char_p
        
        self.lib.tinyasr_set_threads.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        self.lib.tinyasr_set_threads.restype = None
    
    def load_file(self, asr_path: str, vad_path: str) -> None:
        """Load TinyASR and VAD models from files."""
        err_buf = ctypes.create_string_buffer(512)
        
        self.models = self.lib.tinyasr_load_file(
            asr_path.encode('utf-8'),
            vad_path.encode('utf-8'),
            err_buf,
            512
        )
        
        if not self.models:
            error_msg = err_buf.value.decode('utf-8')
            raise TinyASRError(f"Failed to load TinyASR models: {error_msg}")
        
        logger.info("TinyASR models loaded successfully")
    
    def set_threads(self, threads: int) -> None:
        """Set number of threads for TinyASR."""
        if not self.models:
            raise TinyASRError("TinyASR models not loaded")
        
        self.lib.tinyasr_set_threads(self.models, threads)
    
    def get_languages(self) -> List[str]:
        """Get list of supported languages."""
        if not self.models:
            return []
        
        count = self.lib.tinyasr_lang_count(self.models)
        languages = []
        
        for i in range(count):
            lang_ptr = self.lib.tinyasr_lang(self.models, i)
            if lang_ptr:
                languages.append(lang_ptr.decode('utf-8'))
        
        return languages
    
    def __del__(self):
        if self.models:
            self.lib.tinyasr_free(self.models)


class TinyASRFile:
    """Python wrapper for TinyASR file transcription."""
    
    def __init__(self, lib: ctypes.CDLL, models: TinyASRModels, language: str, beam: int = 4):
        self.lib = lib
        self.models = models
        self.file = None
        
        # Define function signatures
        self.lib.tinyasr_file_new.argtypes = [
            ctypes.c_void_p,  # models
            ctypes.c_char_p,  # language
            ctypes.c_uint32,  # beam
            ctypes.c_char_p,  # err
            ctypes.c_size_t   # err_len
        ]
        self.lib.tinyasr_file_new.restype = ctypes.c_void_p
        
        self.lib.tinyasr_file_free.argtypes = [ctypes.c_void_p]
        self.lib.tinyasr_file_free.restype = None
        
        self.lib.tinyasr_file_push.argtypes = [
            ctypes.c_void_p,
            ctypes.POINTER(ctypes.c_float),
            ctypes.c_size_t
        ]
        self.lib.tinyasr_file_push.restype = None
        
        self.lib.tinyasr_file_finish.argtypes = [ctypes.c_void_p]
        self.lib.tinyasr_file_finish.restype = None
        
        self.lib.tinyasr_file_next.argtypes = [ctypes.c_void_p]
        self.lib.tinyasr_file_next.restype = ctypes.c_char_p
        
        self.lib.tinyasr_file_progress.argtypes = [ctypes.c_void_p]
        self.lib.tinyasr_file_progress.restype = ctypes.c_float
        
        # Create file transcription session
        err_buf = ctypes.create_string_buffer(512)
        self.file = self.lib.tinyasr_file_new(
            models.models,
            language.encode('utf-8'),
            beam,
            err_buf,
            512
        )
        
        if not self.file:
            error_msg = err_buf.value.decode('utf-8')
            raise TinyASRError(f"Failed to create TinyASR file session: {error_msg}")
    
    def push(self, audio: np.ndarray) -> None:
        """Push audio chunk for transcription."""
        if not self.file:
            raise TinyASRError("TinyASR file session not initialized")
        
        if audio.dtype != np.float32:
            audio = audio.astype(np.float32)
        
        audio_ptr = audio.ctypes.data_as(ctypes.POINTER(ctypes.c_float))
        self.lib.tinyasr_file_push(self.file, audio_ptr, len(audio))
    
    def finish(self) -> None:
        """Mark end of audio input."""
        if not self.file:
            raise TinyASRError("TinyASR file session not initialized")
        
        self.lib.tinyasr_file_finish(self.file)
    
    def next(self) -> Optional[List[dict]]:
        """Get next chunk of transcription results."""
        if not self.file:
            return None
        
        result_ptr = self.lib.tinyasr_file_next(self.file)
        
        if not result_ptr:
            return None
        
        result_json = result_ptr.decode('utf-8')
        return json.loads(result_json)
    
    def get_progress(self) -> float:
        """Get transcription progress (0.0 to 1.0)."""
        if not self.file:
            return -1.0
        
        return self.lib.tinyasr_file_progress(self.file)
    
    def __del__(self):
        if self.file:
            self.lib.tinyasr_file_free(self.file)


class TinyASR:
    """Main TinyASR interface."""
    
    def __init__(self, library_path: Path):
        """
        Initialize TinyASR library.
        
        Args:
            library_path: Path to libtinyasr.so/.dll/.dylib
        """
        if not library_path.exists():
            raise TinyASRError(f"TinyASR library not found: {library_path}")
        
        try:
            self.lib = ctypes.CDLL(str(library_path))
            logger.info(f"Loaded TinyASR library from {library_path}")
        except OSError as e:
            raise TinyASRError(f"Failed to load TinyASR library: {e}")
        
        self.tinylid: Optional[TinyLIDModel] = None
        self.models: dict[str, TinyASRModels] = {}
    
    def load_tinylid(self, model_path: Path, vad_path: Optional[Path] = None) -> None:
        """
        Load TinyLID language identification model.
        
        Args:
            model_path: Path to tinylid.bin
            vad_path: Optional path to silero_vad.onnx
        """
        if not model_path.exists():
            raise TinyASRError(f"TinyLID model not found: {model_path}")
        
        with open(model_path, 'rb') as f:
            model_data = f.read()
        
        self.tinylid = TinyLIDModel(self.lib)
        self.tinylid.load(model_data)
        
        if vad_path and vad_path.exists():
            with open(vad_path, 'rb') as f:
                vad_data = f.read()
            self.tinylid.set_vad(vad_data)
            logger.info("VAD loaded for TinyLID")
    
    def load_model(self, model_name: str, asr_path: Path, vad_path: Path) -> None:
        """
        Load a TinyASR language model.
        
        Args:
            model_name: Identifier for the model (e.g., "en", "multilang")
            asr_path: Path to .tzf model file
            vad_path: Path to silero_vad.onnx
        """
        if not asr_path.exists():
            raise TinyASRError(f"ASR model not found: {asr_path}")
        if not vad_path.exists():
            raise TinyASRError(f"VAD model not found: {vad_path}")
        
        models = TinyASRModels(self.lib)
        models.load_file(str(asr_path), str(vad_path))
        
        self.models[model_name] = models
        logger.info(f"Loaded TinyASR model '{model_name}' with languages: {models.get_languages()}")
    
    def detect_language(self, audio: np.ndarray, candidates: str = "") -> Tuple[str, float]:
        """
        Detect language from audio using TinyLID.
        
        Args:
            audio: Mono float32 audio at 16kHz
            candidates: Comma-separated language codes
        
        Returns:
            (language_code, confidence)
        """
        if not self.tinylid:
            raise TinyASRError("TinyLID not loaded")
        
        return self.tinylid.detect(audio, candidates)
    
    def transcribe_file(
        self,
        audio: np.ndarray,
        language: str,
        model_name: str = "multilang",
        beam: int = 4,
        chunk_size: int = 480000  # 30 seconds at 16kHz
    ) -> List[dict]:
        """
        Transcribe audio file.
        
        Args:
            audio: Mono float32 audio at 16kHz
            language: Language code (e.g., "en", "de")
            model_name: Which model to use
            beam: Beam search width
            chunk_size: Audio chunk size for processing
        
        Returns:
            List of word dictionaries with text, start, end
        """
        if model_name not in self.models:
            raise TinyASRError(f"Model '{model_name}' not loaded")
        
        file_session = TinyASRFile(self.lib, self.models[model_name], language, beam)
        
        # Push audio in chunks
        for i in range(0, len(audio), chunk_size):
            chunk = audio[i:i + chunk_size]
            file_session.push(chunk)
        
        file_session.finish()
        
        # Collect all results
        all_words = []
        while True:
            result = file_session.next()
            if result is None:
                break
            all_words.extend(result)
        
        return all_words
