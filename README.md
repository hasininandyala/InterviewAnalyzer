# InterviewAnalyzer — AI Mock Interview Coach

InterviewAnalyzer is an AI-powered mock interview application that helps candidates improve their behavioral interview responses using the STAR method: Situation, Task, Action, and Result.

The application uses a locally running Qwen language model to evaluate interview answers and provide structured scores and constructive feedback. It also uses Faster-Whisper to convert audio recordings into text transcripts.

## Features

- **STAR-based evaluation:** Evaluates answers across Situation, Task, Action, and Result.
- **AI-generated feedback:** Provides constructive feedback based on the candidate's response.
- **Structured output:** Returns a score of 0 or 1 for each STAR component, along with written feedback.
- **Audio transcription:** Converts English audio and video recordings into text using Faster-Whisper.
- **Local model execution:** Runs Qwen locally through Ollama.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask, Flask-CORS |
| Language model | Qwen 2.5 3B, Ollama |
| Audio transcription | Faster-Whisper |
| Evaluation framework | STAR method |
| Dataset | Interview questions, candidate answers, and STAR labels |

## Project Structure

```text
InterviewAnalyzer/
├── backend/
│   ├── app.py
│   ├── llm_evaluator.py
│   ├── transcriber.py
│   ├── evaluate_dataset.py
│   ├── test_llm.py
│   └── test_transcriber.py
├── data/
├── training/
├── index.html
├── style.css
├── script.js
├── frontend.js
├── requirements.txt
├── README.md
└── Final_Interview_Training_Dataset.xlsm
```

## Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd InterviewAnalyzer
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install and run Ollama

Download Ollama and pull the Qwen model:

```bash
ollama pull qwen2.5:3b
```

Make sure Ollama is running before starting the evaluator.

## Running the Application

Start the Flask backend from the `backend` directory:

```bash
cd backend
python app.py
```

The backend runs at:

```text
http://localhost:5000
```

## API

### POST `/evaluate`

Evaluates an interview answer using the STAR framework.

**Request body:**

```json
{
  "question": "Tell me about a time you worked on a challenging team project.",
  "answer": "During a group project, I helped organize our team's responsibilities and deadlines."
}
```

**Successful response:**

```json
{
  "situation": 1,
  "task": 1,
  "action": 1,
  "result": 0,
  "feedback": "Your answer demonstrates the situation, task, and action components. Consider explaining the outcome of your actions."
}
```

Each STAR score is either `1` (present) or `0` (missing).

The endpoint returns an error if the question or answer is missing or invalid. If the AI evaluator is unavailable, it returns an error response.

## Machine Learning Components

### STAR Evaluator — `backend/llm_evaluator.py`

Uses the locally hosted Qwen 2.5 3B model through Ollama to evaluate interview answers.

The evaluator:
- Assesses Situation, Task, Action, and Result independently.
- Uses structured JSON output.
- Validates the model's scores and feedback.
- Provides constructive feedback based on the evaluation.

### Audio Transcriber — `backend/transcriber.py`

Uses Faster-Whisper with the `base.en` model to transcribe English audio recordings.

The function `transcribe_recording(file_path)` accepts a recording path and returns the transcript as a string.

## Model Evaluation

The evaluator was tested against 52 labeled examples from the interview training dataset.

| STAR Component | Accuracy |
|---|---:|
| Situation | 73.08% |
| Task | 53.85% |
| Action | 84.62% |
| Result | 69.23% |
| **Overall** | **70.19%** |

Accuracy measures agreement with the dataset's existing labels.

## Audio Testing

The transcription function was tested with recordings covering:
- Clear speech
- Speech with pauses
- Background noise
- Short recordings
- Approximately one-minute recordings
- Browser-generated WebM audio

## Team Contributions

1. Frontend development
2. Backend development and application integration
3. Machine learning, LLM evaluation, and audio transcription
4. Dataset preparation and evaluation

## Future Improvements

- Integrate audio transcription directly into the Flask application.
- Improve STAR scoring consistency, particularly Task identification.
- Expand evaluation using additional labeled interview responses.
- Improve transcription error handling and support for additional recording formats.
- Further improve feedback quality and specificity.
