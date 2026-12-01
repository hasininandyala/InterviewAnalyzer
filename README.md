# InterviewAnalyzer — AI Mock Interview Coach

InterviewAnalyzer is an AI-powered mock interview application that helps users practice behavioral interview questions and receive feedback based on the STAR method: Situation, Task, Action, and Result.

The project uses a locally hosted Qwen language model to evaluate written interview answers and Faster-Whisper to transcribe audio recordings.

## Project Components

- **Frontend:** HTML, CSS, and JavaScript
- **Backend:** Python and Flask
- **LLM Evaluation:** Ollama with Qwen 2.5 3B
- **Speech-to-Text:** Faster-Whisper (`base.en`)
- **Evaluation Dataset:** Interview questions, candidate responses, and STAR component labels

## Machine Learning Implementation

### 1. STAR Answer Evaluation

File: `backend/llm_evaluator.py`

The evaluator uses the locally hosted `qwen2.5:3b` model through Ollama to assess interview answers.

Each answer receives four independent binary scores:

| Component | Description |
|---|---|
| Situation | Identifies the relevant context or challenge |
| Task | Identifies the candidate's responsibility or objective |
| Action | Describes specific actions taken by the candidate |
| Result | Identifies the outcome or impact |

The evaluator returns structured JSON containing the four scores and constructive feedback.

The implementation includes:
- Structured JSON output validation
- Independent STAR component scoring
- Input validation
- Feedback consistency rules
- Fallback feedback when the model returns empty feedback

**Main function:** `evaluate_interview(question, answer)`

### 2. Speech-to-Text Transcription

File: `backend/transcriber.py`

The transcription module uses Faster-Whisper with the English


## Meeting 5: ML Implementation and Integration

### 1. Language Model

- **Model:** Qwen 2.5 3B
- **Model identifier:** `qwen2.5:3b`
- **Runtime:** Ollama
- **Purpose:** Evaluate interview responses using the STAR framework.
- **Output:** Structured JSON containing binary scores (0 or 1) for Situation, Task, Action, and Result, along with written feedback.

The evaluation prompt was refined to score each STAR component independently and require explicit evidence from the candidate's response. Feedback is generated to remain consistent with the assigned scores.

### 2. Speech-to-Text

- **Library:** Faster-Whisper
- **Model:** `base.en`
- **Device:** CPU
- **Compute type:** int8
- **Language:** English

The transcription component converts recorded interview responses into text before passing them to the language model for evaluation.

### 3. Backend Integration

The Flask backend supports two evaluation methods:

- `/evaluate`: Evaluates typed interview responses.
- `/evaluate-recording`: Accepts an audio/video recording, transcribes it, and evaluates the resulting transcript.

The recording workflow is:

1. User submits a recording.
2. Backend receives the uploaded file.
3. Faster-Whisper transcribes the recording.
4. The transcript is passed to the Qwen model.
5. The backend returns the transcript, STAR scores, and feedback.
6. The frontend displays the results.

### 4. Evaluation Results

A total of 52 labeled answers were evaluated.

| Metric | Result |
|---|---:|
| Overall | 77.88% |
| Situation | 75.00% |
| Task | 69.23% |
| Action | 84.62% |
| Result | 82.69% |

### 5. Testing

The following functionality was tested:

- Typed-answer evaluation through the Flask API.
- Audio transcription using Faster-Whisper.
- Browser-recorded WebM audio.
- Recording submission through the frontend.
- End-to-end transcription and STAR evaluation.
- Display of the transcript, STAR scores, and feedback.

### 6. Limitations and Future Improvements

Potential areas for improvement include:

- Improving consistency when scoring borderline STAR responses.
- Reducing transcription errors, especially with unclear audio.
- Testing with a larger and more diverse set of labeled interview responses.
- Improving evaluation accuracy and feedback quality.
- Supporting additional recording formats and testing them individually.

### Software Versions

| Component | Version / Configuration |
|---|---|
| Qwen model | `qwen2.5:3b` |
| Ollama | `0.40.16` |
| Faster-Whisper | `1.2.1` |
| Whisper model | `base.en` |
| Device | CPU |
| Compute type | `int8` |
| Language | English |