
import json
from ollama import chat


MODEL_NAME = "qwen2.5:3b"


# Defines the exact JSON structure that Ollama must return.
STAR_SCHEMA = {
    "type": "object",
    "properties": {
        "situation": {
            "type": "integer",
            "enum": [0, 1]
        },
        "task": {
            "type": "integer",
            "enum": [0, 1]
        },
        "action": {
            "type": "integer",
            "enum": [0, 1]
        },
        "result": {
            "type": "integer",
            "enum": [0, 1]
        },
        "feedback": {
            "type": "string"
        }
    },
    "required": [
        "situation",
        "task",
        "action",
        "result",
        "feedback"
    ],
    "additionalProperties": False
}


SYSTEM_PROMPT = """
You are an interview evaluator. Your job is to assess how well a
candidate's answer demonstrates the four components of the STAR method.

Evaluate only the candidate's answer in relation to the interview question.

Score each component independently:
1 = Present
0 = Missing

STAR SCORING RULES

1. SITUATION
Score 1 if the answer establishes a relevant context, event,
circumstance, challenge, or problem.

The situation can be brief. It does not need extensive background
information.

Score 0 only if no relevant context or circumstance is established.

2. TASK
Score 1 if the candidate states or clearly implies their
responsibility, role, assignment, objective, or goal.

The candidate does not need to use the word "task."

Score 0 only if their responsibility or objective cannot be identified.

3. ACTION
Score 1 if the candidate describes at least one specific action
they personally took.

Actions may be described using "I" or clearly attributed to the
candidate.

Do not award Action merely because the answer describes what a team
did, what happened, or what the candidate was responsible for.

Score 0 if no personal action is described.

4. RESULT
Score 1 if the answer describes an outcome, consequence, impact,
achievement, or lesson learned.

Results do not need numerical measurements or statistics.

Score 0 only if no outcome or consequence is communicated.

IMPORTANT EVALUATION RULES

- Score all four components independently.
- A missing component must not automatically cause another
  component to receive 0.
- Accept concise but clear evidence. Do not demand unnecessary detail.
- Recognize information that is clearly implied, but do not invent
  information that the candidate never communicated.
- Do not confuse the candidate's responsibility (Task) with the
  actions they took (Action).
- Do not confuse describing a problem (Situation) with describing
  its outcome (Result).
- Base every score on the actual wording of the answer.
- Do not penalize an answer simply because it lacks a numerical result.
- Make sure your feedback agrees with the scores.
- Never say a component is missing if the answer contains sufficient
  evidence for it.
- Give constructive, specific feedback identifying what the candidate
  did well and what they could add or clarify.

FEEDBACK RULES

Your feedback should:
- Identify the STAR components the candidate demonstrated.
- Identify components that are genuinely missing or unclear.
- Give at least one specific suggestion for improvement when needed.
- Avoid contradicting the four scores.
- Be concise and constructive.

Return valid JSON only, following the required schema.
Do not include markdown or additional text outside the JSON.
"""


def create_fallback_feedback(scores):
    """
    Creates feedback if the model returns empty or invalid feedback.
    """

    present = [
        component.capitalize()
        for component, score in scores.items()
        if score == 1
    ]

    missing = [
        component.capitalize()
        for component, score in scores.items()
        if score == 0
    ]

    if len(missing) == 0:
        return (
            "Your answer demonstrates all four STAR components. "
            "Consider adding more specific details to make your "
            "response even stronger."
        )

    if len(present) == 0:
        return (
            "Your answer needs more detail. Try explaining the "
            "situation, your responsibility, the actions you took, "
            "and the outcome."
        )

    return (
        f"You demonstrated: {', '.join(present)}. "
        f"Consider adding more detail about: {', '.join(missing)}."
    )


def evaluate_interview(question, answer):
    """
    Evaluates an interview answer using the STAR method.

    Args:
        question (str): The interview question.
        answer (str): The candidate's response.

    Returns:
        dict: STAR scores and constructive feedback.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Interview question cannot be empty.")

    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("Interview answer cannot be empty.")

    user_prompt = f"""
INTERVIEW QUESTION:
{question}

CANDIDATE'S ANSWER:
{answer}

Evaluate the candidate's answer using the STAR scoring rules.

Return:
- situation: 0 or 1
- task: 0 or 1
- action: 0 or 1
- result: 0 or 1
- feedback: constructive feedback consistent with the scores

Remember:
Only award a score of 1 when the answer provides evidence for
that specific component. Do not invent evidence.
"""

    response = chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        format=STAR_SCHEMA,
        options={
            "temperature": 0
        }
    )

    # Extract the model's JSON response.
    response_content = response.message.content

    try:
        evaluation = json.loads(response_content)
    except (json.JSONDecodeError, TypeError):
        raise ValueError(
            "The model returned an invalid JSON response. "
            "Try running the evaluation again."
        )

    # Make sure all required STAR fields are present.
    required_fields = [
        "situation",
        "task",
        "action",
        "result",
        "feedback"
    ]

    for field in required_fields:
        if field not in evaluation:
            raise ValueError(
                f"The model response is missing the '{field}' field."
            )

    # Validate that every STAR score is an integer 0 or 1.
    score_fields = [
        "situation",
        "task",
        "action",
        "result"
    ]

    for field in score_fields:
        score = evaluation[field]

        # bool is a subclass of int in Python, so reject it explicitly.
        if type(score) is not int or score not in (0, 1):
            raise ValueError(
                f"Invalid score for '{field}': {score}. "
                "Scores must be integers 0 or 1."
            )

    # Replace empty or invalid feedback with generated feedback.
    if (
        not isinstance(evaluation["feedback"], str)
        or not evaluation["feedback"].strip()
    ):
        scores = {
            field: evaluation[field]
            for field in score_fields
        }

        evaluation["feedback"] = create_fallback_feedback(scores)

    return evaluation
