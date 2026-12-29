"""Generate subtitles from transcription with VAD-based segmentation."""

import logging
import re
from typing import List

logger = logging.getLogger(__name__)


class SubtitleSegment:
    """Represents a subtitle segment."""
    
    def __init__(self, index: int, start: float, end: float, text: str):
        self.index = index
        self.start = start
        self.end = end
        self.text = text.strip()
    
    def to_srt(self) -> str:
        """Convert to SRT format."""
        start_time = self._format_timestamp(self.start)
        end_time = self._format_timestamp(self.end)
        return f"{self.index}\n{start_time} --> {end_time}\n{self.text}\n"
    
    def to_vtt(self) -> str:
        """Convert to WebVTT format."""
        start_time = self._format_timestamp(self.start, vtt=True)
        end_time = self._format_timestamp(self.end, vtt=True)
        return f"{start_time} --> {end_time}\n{self.text}\n"
    
    @staticmethod
    def _format_timestamp(seconds: float, vtt: bool = False) -> str:
        """Format timestamp for subtitles."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        
        separator = "." if vtt else ","
        return f"{hours:02d}:{minutes:02d}:{secs:02d}{separator}{millis:03d}"


class SubtitleGenerator:
    """Generate subtitles from TinyASR transcription with hybrid segmentation."""
    
    # Maximum characters per subtitle line
    MAX_CHARS_PER_LINE = 42
    MAX_CHARS_PER_SEGMENT = 84
    
    # Minimum pause duration to split segments (seconds)
    MIN_PAUSE_DURATION = 0.3
    
    # Sentence-ending punctuation
    SENTENCE_ENDINGS = {'.', '!', '?', '。', '！', '？'}
    
    # Clause punctuation (can split within sentence)
    CLAUSE_PUNCTUATION = {',', ';', ':', '，', '；', '：'}
    
    @staticmethod
    def generate_segments(words: List[dict]) -> List[SubtitleSegment]:
        """
        Generate subtitle segments from word-level timestamps.
        
        Uses hybrid approach:
        - VAD pauses for natural breaks
        - Punctuation for semantic boundaries
        - Character limits for readability
        
        Args:
            words: List of dicts with 'text', 'start', 'end' keys
        
        Returns:
            List of SubtitleSegment objects
        """
        if not words:
            return []
        
        segments = []
        current_words = []
        current_start = words[0]['start']
        segment_index = 1
        
        for i, word in enumerate(words):
            current_words.append(word)
            current_text = ' '.join(w['text'] for w in current_words)
            
            # Check if we should split
            should_split = False
            
            # 1. Check for sentence ending
            if word['text'].rstrip()[-1:] in SubtitleGenerator.SENTENCE_ENDINGS:
                should_split = True
            
            # 2. Check for long pause (if not last word)
            elif i < len(words) - 1:
                pause = words[i + 1]['start'] - word['end']
                if pause >= SubtitleGenerator.MIN_PAUSE_DURATION:
                    should_split = True
            
            # 3. Check for character limit
            if len(current_text) >= SubtitleGenerator.MAX_CHARS_PER_SEGMENT:
                # Try to split at clause punctuation
                split_at = SubtitleGenerator._find_split_point(current_words)
                if split_at > 0:
                    # Split at that point
                    split_words = current_words[:split_at]
                    segments.append(
                        SubtitleGenerator._create_segment(
                            split_words, segment_index, current_start
                        )
                    )
                    segment_index += 1
                    current_words = current_words[split_at:]
                    current_start = current_words[0]['start']
                else:
                    # Force split at current word
                    should_split = True
            
            # Create segment if splitting
            if should_split:
                segments.append(
                    SubtitleGenerator._create_segment(
                        current_words, segment_index, current_start
                    )
                )
                segment_index += 1
                current_words = []
                if i < len(words) - 1:
                    current_start = words[i + 1]['start']
        
        # Add remaining words
        if current_words:
            segments.append(
                SubtitleGenerator._create_segment(
                    current_words, segment_index, current_start
                )
            )
        
        logger.info(f"Generated {len(segments)} subtitle segments from {len(words)} words")
        return segments
    
    @staticmethod
    def _find_split_point(words: List[dict]) -> int:
        """Find best point to split words at clause punctuation."""
        # Look backwards for punctuation
        for i in range(len(words) - 1, 0, -1):
            if words[i]['text'].rstrip()[-1:] in SubtitleGenerator.CLAUSE_PUNCTUATION:
                return i + 1
        return 0
    
    @staticmethod
    def _create_segment(words: List[dict], index: int, start: float) -> SubtitleSegment:
        """Create a subtitle segment from words."""
        text = ' '.join(w['text'] for w in words)
        end = words[-1]['end']
        
        # Format text for readability (break long lines)
        formatted_text = SubtitleGenerator._format_text(text)
        
        return SubtitleSegment(index, start, end, formatted_text)
    
    @staticmethod
    def _format_text(text: str) -> str:
        """Format text with line breaks for readability."""
        if len(text) <= SubtitleGenerator.MAX_CHARS_PER_LINE:
            return text
        
        # Try to split at middle space
        words = text.split()
        if len(words) <= 1:
            return text
        
        # Find split point closest to middle
        mid_point = len(text) // 2
        best_split = 0
        best_distance = float('inf')
        
        current_pos = 0
        for i, word in enumerate(words[:-1]):
            current_pos += len(word) + 1  # +1 for space
            distance = abs(current_pos - mid_point)
            if distance < best_distance:
                best_distance = distance
                best_split = i + 1
        
        line1 = ' '.join(words[:best_split])
        line2 = ' '.join(words[best_split:])
        
        return f"{line1}\n{line2}"
    
    @staticmethod
    def to_srt(segments: List[SubtitleSegment]) -> str:
        """Convert segments to SRT format."""
        return '\n'.join(seg.to_srt() for seg in segments)
    
    @staticmethod
    def to_vtt(segments: List[SubtitleSegment]) -> str:
        """Convert segments to WebVTT format."""
        header = "WEBVTT\n\n"
        content = '\n'.join(seg.to_vtt() for seg in segments)
        return header + content
    
    @staticmethod
    def to_text(segments: List[SubtitleSegment]) -> str:
        """Convert segments to plain text."""
        return ' '.join(seg.text.replace('\n', ' ') for seg in segments)
