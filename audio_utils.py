import io
import os
from datetime import datetime


def save_audio_file(audio_data: bytes, language: str, topic: str) -> str:
    """
    Generate a filename for the audio file.
    
    Args:
        audio_data: The audio data (not used but kept for consistency)
        language: The language of the podcast
        topic: The topic of the podcast
        
    Returns:
        Generated filename
    """
    # Clean topic for filename
    clean_topic = "".join(c if c.isalnum() else "_" for c in topic)
    clean_topic = clean_topic[:30]  # Limit length
    
    # Generate timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Create filename
    filename = f"linguapod_{language}_{clean_topic}_{timestamp}.mp3"
    
    return filename


def get_audio_bytes(audio_data: bytes) -> bytes:
    """
    Convert audio data to bytes for download.
    
    Args:
        audio_data: Raw audio data
        
    Returns:
        Audio data as bytes
    """
    return audio_data
