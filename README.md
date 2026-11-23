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
