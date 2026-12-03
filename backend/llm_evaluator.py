
import json
from unittest import result
from ollama import chat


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
                    "If all four scores are 1, do not say any component is missing. "
                    "Provide one specific improvement suggestion. "
                    "Return only valid JSON with these exact fields: "
                    "situation, task, action, result, feedback. "
                    "The four scores must be integers, not strings."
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
        format="json",
        options={"temperature": 0}
    )

    result = json.loads(response.message.content)
    print("RAW QWEN RESPONSE:", response.message.content)
    print("PARSED RESULT:", result)

    required_keys = {
        "situation", "task", "action", "result", "feedback"
    }

    if not required_keys.issubset(result.keys()):
        raise ValueError("Missing required JSON fields")

    for key in ("situation", "task", "action", "result"):
        if type(result[key]) is not int or result[key] not in (0, 1):
            raise ValueError(f"Invalid STAR score: {key}")

    if not isinstance(result["feedback"], str):
        raise ValueError("Invalid feedback")

    return result
