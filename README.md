# InterviewAnalyzer
# AI Mock Interview Coach

An interview practice website that uses AI to
evaluate answers using the STAR framework.

## Project Components

- Frontend: HTML, CSS, JavaScript
- Backend: Python and Flask
- Machine Learning: Pretrained LLM with future fine-tuning
- Dataset: Interview questions, answers, and STAR labels

## Team Roles

1. Frontend
2. Backend
3. LLM and fine-tuning
4. Dataset preparation

## Running the Flask Backend

1. Clone the repository.
2. Open the project in VS Code.
3. Create and activate a Python virtual environment.
4. Install dependencies:

   pip install -r requirements.txt

5. Start Flask:

   python backend/app.py

The backend runs at http://127.0.0.1:5000.

### API Endpoint

POST /evaluate

Request:
{
  "question": "Describe teamwork",
  "answer": "I organized tasks for my team."
}

Response:
{
  "situation": 1,
  "task": 0,
  "action": 1,
  "result": 0,
  "feedback": "Test feedback: Your answer was received."
}

The STAR scores are placeholders until AI evaluation is integrated.