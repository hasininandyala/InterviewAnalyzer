from pathlib import Path
from transcriber import transcribe_recording

audio_path = Path(__file__).resolve().parent.parent / "test_audio.m4a"

transcript = transcribe_recording(str(audio_path))

print("Transcript:", transcript)