import os
import tempfile
from unittest import result

from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.exceptions import RequestEntityTooLarge

from llm_evaluator import evaluate_interview
from transcriber import transcribe_recording

# Create Flask application
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 50 * 1024 * 1024

# Allow the frontend website to communicate with Flask
CORS(app, resources={
    r"/evaluate": {
        "origins": [
            "http://localhost:5500",
            "http://127.0.0.1:5500"
        ]
    }
})


# Homepage
@app.route("/")
def home():
    return "Backend is running!"


# Test endpoint
@app.route("/test")
def test():
    return jsonify({
        "message": "Python backend works!"
    })


# Interview evaluation endpoint
@app.route("/evaluate", methods=["POST"])
def evaluate():
    # Receive data from the frontend
    data = request.get_json(silent=True) or {}

    question = data.get("question", "")
    answer = data.get("answer", "")

    # Check if the input is valid
    if not isinstance(question, str) or not isinstance(answer, str):
        return jsonify({
            "error": "Invalid input"
        }), 400

    # Check for missing question or answer
    if not question.strip() or not answer.strip():
        return jsonify({
            "error": "Missing question or answer"
        }), 400

    # Temporary feedback (AI will replace this later)
    # Generate AI feedback using the local Qwen model
    try:
        result = evaluate_interview(question, answer)
        return jsonify(result)

    except Exception as error:
        print(f"LLM evaluation error: {error}")
        return jsonify({
        "error": "The AI evaluator is currently unavailable. Please try again."
        }), 503


@app.route("/evaluate-recording", methods=["POST"])
def evaluate_recording():
    # Step 1: Receive question and recording
    question = request.form.get("question", "")
    recording = request.files.get("recording")

    # Step 2: Validate the question
    if not isinstance(question, str) or not question.strip():
        return jsonify({
            "error": "Missing interview question"
        }), 400

    # Step 3: Check whether a recording was uploaded
    if recording is None or not recording.filename:
        return jsonify({
            "error": "No recording uploaded"
        }), 400

    # Step 4: Check supported file extensions
    extension = os.path.splitext(
        recording.filename.lower()
    )[1]

    allowed_extensions = {
        ".wav", ".mp3", ".m4a",
        ".mp4", ".webm"
    }

    if extension not in allowed_extensions:
        return jsonify({
            "error": "Unsupported recording format"
        }), 400

    # Step 5: Save the recording temporarily
    file_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=False
        ) as temp_file:
            file_path = temp_file.name
            recording.save(temp_file)

        # Check whether the file is empty
        if os.path.getsize(file_path) == 0:
            return jsonify({
                "error": "Recording is empty"
            }), 400

        # Step 6: Whisper converts recording to text
        
        # Convert recording to text
        print("Starting Whisper transcription...", flush=True)

        transcript = transcribe_recording(file_path)

        print("WHISPER TRANSCRIPT:", transcript, flush=True)

        if not isinstance(transcript, str) or not transcript.strip():
            return jsonify({
                "error": "No speech was detected"
            }), 400

        # Send transcript to Qwen
        print("Starting Qwen evaluation...", flush=True)

        result = evaluate_interview(
            question.strip(),
            transcript.strip()
        )

        print("QWEN RESULT:", result, flush=True)


        # Step 8: Return transcript and STAR feedback
        return jsonify({
            **result,
            "transcript": transcript
        }), 200

    except Exception:
        app.logger.exception("Recording evaluation failed")

        return jsonify({
            "error": "Recording evaluation is unavailable"
        }), 503

    finally:
        # Step 9: Delete the temporary recording
        if file_path and os.path.exists(file_path):
            os.remove(file_path)

@app.errorhandler(RequestEntityTooLarge)
def handle_large_recording(error):
    return jsonify({
        "error": "Recording exceeds the file size limit"
    }), 413

# Start Flask server
if __name__ == "__main__":
    app.run(debug=True, port=5000)

