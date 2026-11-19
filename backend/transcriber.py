from faster_whisper import WhisperModel

model = WhisperModel(
    "base.en",
    device="cpu",
    compute_type="int8"
)

def transcribe_recording(file_path):
    segments, info = model.transcribe(
        file_path,
        language="en",
        beam_size=5
    )

    transcript = " ".join(
        segment.text.strip()
        for segment in segments
    )

    return transcript.strip()