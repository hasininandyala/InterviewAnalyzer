
import json
from ollama import chat


MODEL_NAME = "qwen2.5:3b"


# The model must return exactly these four STAR scores and feedback.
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
You are an interview response evaluator.

Evaluate a candidate's answer using the STAR method:
Situation, Task, Action, and Result.

Score each component independently:
- 1 = The answer contains sufficient explicit evidence.
- 0 = The answer does not contain sufficient evidence.

Evaluate the candidate's answer itself.
Do not use the interview question to fill in missing information.

SITUATION:
Situation describes the background, setting, event, circumstance,
challenge, or problem that explains what was happening.

Award 1 when the answer provides a recognizable context or event.
The situation does NOT need to describe a problem or negative experience.

Examples:
- "Our group was behind schedule."
- "A supervisor said my shift handoffs were difficult to follow."
- "At the library help desk, visitors repeatedly asked where to return loaned equipment."
- "I once sent a club meeting reminder with the wrong room number."
- "Our residence hall wanted to increase turnout at a recycling drive."

A brief but identifiable event or setting can be sufficient.

Award 0 when the answer only states:
- The candidate's responsibility without any surrounding context.
- An isolated action with no identifiable situation.
- An outcome without explaining the circumstances.

Do not require a detailed explanation of the problem.

TASK:
Task describes what the candidate was responsible for,
assigned to do, expected to accomplish, or personally wanted
to achieve.

Award 1 when the answer explicitly identifies the candidate's
responsibility, role, assignment, commitment, expectation,
objective, or personal goal.

Recognize direct responsibility statements, including:
- "I was responsible for..."
- "I was assigned to..."
- "I was expected to..."
- "My goal was to..."
- "I needed to..."
- "I had to..."
- "I owned..."
- "I had agreed to..."
- "I was in charge of..."
- "My role was to..."

Examples:
- "I was responsible for organizing the team."
- "My goal was to finish each set before the night it was due."
- "I was assigned to lead the research portion."
- "I was expected to send the final draft by Friday."
- "I owned the opening section."
- "I had agreed to lead the opening reading activity."
- "I was responsible for preparing the analysis section."

A task can be expressed in a single short sentence.
It does not need to be followed by an explanation of how it
was completed.

Award 0 when the answer only describes a general team goal
without identifying the candidate's own responsibility,
assignment, role, commitment, or objective.

ACTION:
Action describes what the candidate personally did.

Award 1 when the answer identifies at least one specific
action personally taken by the candidate.

Examples:
- "I organized the tasks."
- "I created a schedule."
- "I compared the attendance records."
- "I contacted the team members and divided the work."
- "I asked the other panelists to extend their discussion."
- "I verified totals against the source sheet."
- "I proposed testing both messages on a small sample."

Recognize specific actions even when they are described briefly.

Award 0 when the answer only:
- States a responsibility or assignment.
- Describes what the team or another person did.
- States an intention without describing an action.
- Provides background without a personal action.

Do not require multiple actions.
One specific personal action is sufficient.

RESULT:
Result describes an actual outcome, consequence, impact,
achievement, completion status, or lesson learned.

Award 1 when the answer explicitly states what happened,
what changed, what was completed, or what the candidate learned.

Results can be modest. They do not need to describe a major
achievement or include numerical measurements.

Examples:
- "We finished the project two days early."
- "The team used the confirmed counts in its meeting."
- "The changes reduced processing time."
- "Two classmates asked follow-up questions."
- "The line cleared before the lecture break ended."
- "No incorrect orders were reported."
- "The correct date appeared in the final email before it went out."
- "The team completed all but one task."
- "I learned how to manage deadlines more effectively."

Award 0 when the answer only states:
- What the candidate wanted to happen.
- What the candidate intended to accomplish.
- A goal that has not been confirmed as achieved.
- An action without an identified outcome.
- A responsibility or assignment.

For example:
"My goal was to finish each set before the night it was due."
is Task = 1, but Result = 0 because no outcome is provided.

Do not invent a result simply because an action would reasonably
be expected to produce one.

IMPORTANT DISTINCTIONS:
- Situation = What was happening?
- Task = What was the candidate responsible for accomplishing?
- Action = What did the candidate personally do?
- Result = What actually happened afterward?

The same sentence may provide evidence for multiple components
when it independently contains evidence for each one.

A short answer may receive credit for one or more components
even when the other components are missing.

GENERAL SCORING RULES:
- Evaluate only information explicitly supported by the answer.
- Do not invent or assume missing details.
- Do not use the interview question to fill gaps in the answer.
- Accept concise but clear evidence.
- Do not require formal STAR wording.
- Recognize explicit responsibilities even when expressed in
  short phrases.
- Recognize identifiable situations even when no problem is stated.
- Recognize modest but actual outcomes as Results.
- Score all four components independently.
- Do not automatically assign 0 to one component because
  another component is missing.
- When evidence is genuinely ambiguous, use 0 rather than guessing.

FEEDBACK RULES:
- Explain which STAR components were present and missing.
- Give specific suggestions for improving missing components.
- Keep feedback concise and constructive.
- Feedback MUST agree with the four numerical scores.
- Never say a component is missing if its score is 1.
- Never say a component is present if its score is 0.

Return only valid JSON matching the required schema.
"""



def create_fallback_feedback(scores):
    """
    Creates feedback based on the final STAR scores.
    This is used when the model's feedback is missing or
    when a score is corrected after model evaluation.
    """

    components = {
        "situation": "Situation",
        "task": "Task",
        "action": "Action",
        "result": "Result"
    }

    present = [
        components[key]
        for key in components
        if scores[key] == 1
    ]

    missing = [
        components[key]
        for key in components
        if scores[key] == 0
    ]

    if present:
        feedback = "Your answer included: " + ", ".join(present) + "."

    else:
        feedback = "Your answer did not clearly demonstrate any STAR components."

    if missing:
        feedback += (
            " Consider adding more detail about: "
            + ", ".join(missing)
            + "."
        )

    else:
        feedback += " Your answer addressed all four STAR components."

    return feedback


def correct_situation_score(answer, evaluation):
    """
    Corrects clear Situation false negatives.

    This is a small rule-based check for explicit context
    or challenge descriptions that the model may overlook.
    """

    answer_lower = answer.lower()

    situation_indicators = [
        "behind schedule",
        "falling behind",
        "missed the deadline",
        "facing a challenge",
        "ran into a problem",
        "disagreed",
        "conflict",
        "struggling",
        "unexpected problem",
        "unexpected challenge"
    ]

    if evaluation["situation"] == 0:
        if any(
            phrase in answer_lower
            for phrase in situation_indicators
        ):
            evaluation["situation"] = 1

    return evaluation


def evaluate_interview(question, answer):
    """
    Evaluates an interview answer using the STAR method.

    Args:
        question (str): The interview question.
        answer (str): The candidate's answer.

    Returns:
        dict: STAR scores and feedback.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be a non-empty string.")

    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("Answer must be a non-empty string.")

    user_prompt = f"""
Interview Question:
{question}

Candidate's Answer:
{answer}

Evaluate the candidate's answer using the STAR method.

Remember:
- Score each component independently.
- Award credit for concise but sufficient evidence.
- A clear outcome must receive Result = 1.
- Make sure your feedback agrees with your scores.

Return only JSON matching the required schema.
"""

    try:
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

        response_content = response["message"]["content"]

        evaluation = json.loads(response_content)

        required_fields = [
            "situation",
            "task",
            "action",
            "result",
            "feedback"
        ]

        # Make sure every required field exists.
        for field in required_fields:
            if field not in evaluation:
                raise ValueError(
                    f"Missing required field: {field}"
                )

        # Validate STAR scores.
        score_fields = [
            "situation",
            "task",
            "action",
            "result"
        ]

        for field in score_fields:
            if evaluation[field] not in [0, 1]:
                raise ValueError(
                    f"Invalid score for {field}: {evaluation[field]}"
                )

        # Save the original scores so we can detect corrections.
        original_scores = {
            field: evaluation[field]
            for field in score_fields
        }

        # Apply the Situation correction.
        evaluation = correct_situation_score(
            answer,
            evaluation
        )

        # Check whether any scores changed.
        scores_changed = any(
            evaluation[field] != original_scores[field]
            for field in score_fields
        )

        # If scores changed, regenerate feedback so it agrees
        # with the final scores.
        if scores_changed:
            evaluation["feedback"] = create_fallback_feedback(
                evaluation
            )

        # Use fallback feedback if the model returned empty feedback.
        elif not isinstance(evaluation["feedback"], str) or not evaluation["feedback"].strip():
            evaluation["feedback"] = create_fallback_feedback(
                evaluation
            )

        return evaluation

    except Exception as error:
        print(f"Error evaluating interview answer: {error}")

        raise
