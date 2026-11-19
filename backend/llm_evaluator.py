
import json
from ollama import chat

STAR_SCHEMA = {
    "type": "object",
    "properties": {
        "situation": {"type": "integer", "enum": [0, 1]},
        "task": {"type": "integer", "enum": [0, 1]},
        "action": {"type": "integer", "enum": [0, 1]},
        "result": {"type": "integer", "enum": [0, 1]},
        "feedback": {"type": "string"}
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

def create_fallback_feedback(result):
    """Create feedback when Qwen returns an invalid feedback field."""

    missing = [
        component.capitalize()
        for component in ("situation", "task", "action", "result")
        if result[component] == 0
    ]

    if not missing:
        return (
            "Your answer addresses all four STAR components. "
            "To improve it further, include more specific details "
            "and measurable outcomes."
        )

    return (
        "Your answer is missing or does not clearly explain: "
        + ", ".join(missing)
        + ". Try adding specific details about your experience "
        "and explaining what you accomplished."
    )


def evaluate_interview(question, answer):
    response = chat(
        model="qwen2.5:0.5b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an interview evaluator using the STAR method. "
                    "Evaluate only information explicitly stated in the answer. "
                    "Score Situation, Task, Action, and Result independently. "
                    "Give each component an integer score of 1 if present "
                    "and 0 if missing. "
                    "Feedback must agree with the four scores. "
                    "Provide one specific improvement suggestion. "
                    "Return only JSON with these exact fields: "
                    "situation, task, action, result, feedback. "
                    "The four scores must be integers, not strings. "
                    "Feedback must be a plain text string."
                )
            },
            {
                "role": "user",
                "content": (
                    f"Interview question: {question}\n"
                    f"Candidate answer: {answer}"
                )
            }
        ],
        format=STAR_SCHEMA,
        options={"temperature": 0}
    )

    print("Raw Qwen response:", response.message.content)

    result = json.loads(response.message.content)

    required_keys = {
        "situation", "task", "action", "result", "feedback"
    }

    if not required_keys.issubset(result.keys()):
        raise ValueError("Missing required JSON fields")

    for key in ("situation", "task", "action", "result"):
        if type(result[key]) is not int or result[key] not in (0, 1):
            raise ValueError(f"Invalid STAR score: {key}")

    if not isinstance(result["feedback"], str) or not result["feedback"].strip():
        print("Qwen returned invalid feedback. Using fallback feedback.")
        result["feedback"] = create_fallback_feedback(result)

    return result
