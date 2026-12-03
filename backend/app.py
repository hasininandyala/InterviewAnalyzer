import os
import tempfile
from unittest import result

from flask import Flask, request, jsonify
from flask_cors import CORS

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
    },
    r"/evaluate-recording": {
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


# Start Flask server
if __name__ == "__main__":
    app.run(debug=True, port=5000)
