
from pathlib import Path

from faster_whisper import WhisperModel


# Load the English transcription model.
model = WhisperModel(
    "base.en",
    device="cpu",
    compute_type="int8"
)


def transcribe_recording(file_path):
    """
    Transcribes an audio or video recording into text.

    Args:
        file_path (str): Path to the recording.

    Returns:
        str: The completed transcript.

    Raises:
        ValueError: If the file path is invalid or no speech is detected.
        FileNotFoundError: If the recording does not exist.
        RuntimeError: If transcription fails.
    """

    # Validate the file path.
    if not isinstance(file_path, (str, Path)) or not str(file_path).strip():
        raise ValueError("A valid recording file path is required.")

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Recording not found: {file_path}"
        )

    if not file_path.is_file():
        raise ValueError(
            f"The provided path is not a file: {file_path}"
        )

    try:
        # Transcribe the recording.
        segments, info = model.transcribe(
            str(file_path),
            language="en",
            beam_size=5
        )

        # Combine all transcription segments.
        transcript = " ".join(
            segment.text.strip()
            for segment in segments
        ).strip()

        if not transcript:
            raise ValueError(
                "No speech could be detected in the recording."
            )

        return transcript

    except ValueError:
        raise

    except Exception as error:
        raise RuntimeError(
            f"Transcription failed: {error}"
        ) from error
