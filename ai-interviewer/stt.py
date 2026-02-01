"""
Speech-to-Text Module using OpenAI Whisper
Handles audio transcription for interview answers
"""

import whisper
import os
from typing import Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SpeechToText:
    """Whisper-based speech-to-text transcription"""
    
    def __init__(self, model_size: str = "base"):
        """
        Initialize Whisper model
        
        Args:
            model_size: Model size (tiny, base, small, medium, large)
        """
        self.model_size = model_size
        self.model = None
        logger.info(f"Initializing Whisper model: {model_size}")
        
    def load_model(self):
        """Load the Whisper model (lazy loading)"""
        if self.model is None:
            logger.info(f"Loading Whisper {self.model_size} model...")
            self.model = whisper.load_model(self.model_size)
            logger.info("Whisper model loaded successfully")
    
    def transcribe(self, audio_path: str, language: str = "en") -> dict:
        """
        Transcribe audio file to text
        
        Args:
            audio_path: Path to audio file
            language: Language code (default: English)
            
        Returns:
            dict with 'text' and 'language' keys
        """
        self.load_model()
        
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        logger.info(f"Transcribing audio: {audio_path}")
        
        # Transcribe with Whisper
        result = self.model.transcribe(
            audio_path,
            language=language,
            fp16=False  # Use FP32 for CPU compatibility
        )
        
        transcript = result["text"].strip()
        detected_language = result.get("language", language)
        
        logger.info(f"Transcription complete: {len(transcript)} characters")
        
        return {
            "text": transcript,
            "language": detected_language
        }


# Global instance for reuse
_stt_instance: Optional[SpeechToText] = None


def get_stt_instance(model_size: str = "base") -> SpeechToText:
    """Get or create STT instance (singleton pattern)"""
    global _stt_instance
    if _stt_instance is None:
        _stt_instance = SpeechToText(model_size)
    return _stt_instance


if __name__ == "__main__":
    # Test the STT module
    stt = SpeechToText("base")
    print("STT module initialized successfully")
