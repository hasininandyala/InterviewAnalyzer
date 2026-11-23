
from llm_evaluator import evaluate_interview

question = "Tell me about a time you faced a challenge while working on a team."

test_cases = {
    "Detailed answer": (
        "During a university group project, our team was falling behind "
        "because tasks were not clearly divided. I was responsible for "
        "organizing the work. I created a task tracker, divided the work "
        "among team members, and scheduled progress check-ins. We finished "
        "the project before the deadline and received positive feedback."
    ),

    "Vague answer": (
        "I worked with a team on a project. We had some problems, "
        "but we worked hard and did well."
    ),

    "Incomplete answer": (
        "During a group project, our team was having trouble meeting deadlines."
    ),

    "Partially detailed answer": (
        "My team was falling behind on a project. I organized meetings "
        "and helped divide the work. We eventually finished the project."
    ),

    "Unrelated answer": (
        "My favorite subject in school is mathematics because I enjoy "
        "solving challenging problems."
    )
}

for name, answer in test_cases.items():
    print("\n" + "=" * 50)
    print(name)
    print("=" * 50)

    try:
        result = evaluate_interview(question, answer)
        print("Answer:", answer)
        print("Evaluation:", result)

    except Exception as e:
        print("ERROR:", e)
