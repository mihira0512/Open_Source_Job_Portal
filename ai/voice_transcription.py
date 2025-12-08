"""
Voice Transcription Module
Converts audio to text using OpenAI Whisper model
"""

import io
import base64
import numpy as np
from django.conf import settings

try:
    import whisper
    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False


class VoiceTranscriber:
    """
    Transcribe audio files to text using Whisper
    Supports base64 encoded audio, file uploads, and byte streams
    """
    
    def __init__(self, model_name="tiny"):
        """
        Initialize the transcriber with a Whisper model
        
        Args:
            model_name: Size of whisper model ('tiny', 'base', 'small', 'medium', 'large')
                       Smaller models are faster but less accurate
        """
        if not WHISPER_AVAILABLE:
            raise ImportError("openai-whisper is not installed. Install with: pip install openai-whisper")
        
        self.model = whisper.load_model(model_name)
    
    def transcribe_base64_audio(self, audio_base64, language="en"):
        """
        Transcribe base64 encoded audio
        
        Args:
            audio_base64: Base64 encoded audio string
            language: Language code (e.g., 'en', 'es', 'fr')
            
        Returns:
            dict: {
                'text': transcribed text,
                'language': detected language,
                'confidence': confidence score
            }
        """
        try:
            # Decode base64 to bytes
            audio_bytes = base64.b64decode(audio_base64)
            
            # Convert bytes to audio tensor (PCM format)
            audio_np = np.frombuffer(audio_bytes, np.int16).astype(np.float32) / 32768.0
            
            # Transcribe using Whisper
            result = self.model.transcribe(
                audio_np,
                language=language,
                task="transcribe"
            )
            
            return {
                'text': result['text'],
                'language': result.get('language', language),
                'confidence': result.get('segments', [{}])[0].get('confidence', 0.0)
            }
        except Exception as e:
            return {
                'text': '',
                'error': str(e),
                'confidence': 0.0
            }
    
    def transcribe_file(self, audio_file, language="en"):
        """
        Transcribe audio file
        
        Args:
            audio_file: Django UploadedFile or file-like object
            language: Language code
            
        Returns:
            dict: Transcription result
        """
        try:
            # Read file content
            audio_content = audio_file.read()
            
            # Convert to numpy array
            audio_np = np.frombuffer(audio_content, np.int16).astype(np.float32) / 32768.0
            
            # Transcribe
            result = self.model.transcribe(
                audio_np,
                language=language,
                task="transcribe"
            )
            
            return {
                'text': result['text'],
                'language': result.get('language', language),
                'confidence': result.get('segments', [{}])[0].get('confidence', 0.0)
            }
        except Exception as e:
            return {
                'text': '',
                'error': str(e),
                'confidence': 0.0
            }
    
    def transcribe_byte_stream(self, audio_bytes, language="en"):
        """
        Transcribe audio from byte stream
        
        Args:
            audio_bytes: Byte stream of audio
            language: Language code
            
        Returns:
            dict: Transcription result
        """
        try:
            # Convert bytes to audio tensor
            audio_np = np.frombuffer(audio_bytes, np.int16).astype(np.float32) / 32768.0
            
            # Transcribe
            result = self.model.transcribe(
                audio_np,
                language=language,
                task="transcribe"
            )
            
            return {
                'text': result['text'],
                'language': result.get('language', language),
                'confidence': result.get('segments', [{}])[0].get('confidence', 0.0)
            }
        except Exception as e:
            return {
                'text': '',
                'error': str(e),
                'confidence': 0.0
            }


# Singleton instance for efficient memory usage
_transcriber_instance = None


def get_transcriber():
    """Get or create a transcriber instance"""
    global _transcriber_instance
    if _transcriber_instance is None and WHISPER_AVAILABLE:
        _transcriber_instance = VoiceTranscriber(model_name="tiny")
    return _transcriber_instance
