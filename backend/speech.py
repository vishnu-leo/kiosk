import io
import os
from faster_whisper import WhisperModel

# Load model globally to avoid loading delay on each request
print("Loading faster-whisper model...")
model = WhisperModel("base", compute_type="int8")
print("faster-whisper model loaded!")

def transcribe_audio(audio_bytes):
    """Transcribes audio bytes into text."""
    # We save to a temporary file since faster_whisper expects a file path or file-like object with a specific format
    # But faster_whisper actually supports binary objects that are file-like but it's simpler to use a temp file.
    temp_file = "temp_audio.webm"
    with open(temp_file, "wb") as f:
        f.write(audio_bytes)
        
    try:
        segments, info = model.transcribe(temp_file, beam_size=5)
        text = " ".join([segment.text for segment in segments])
        return text.strip().lower()
    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)
