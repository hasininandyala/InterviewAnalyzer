
import csv
from pathlib import Path

from openpyxl import load_workbook
from backend.llm_evaluator import evaluate_interview


PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKBOOK_PATH = PROJECT_ROOT / "Final_Interview_Training_Dataset.xlsm"
OUTPUT_PATH = PROJECT_ROOT / "evaluation_results.csv"

COMPONENTS = ["situation", "task", "action", "result"]


def main():
    workbook = load_workbook(
        WORKBOOK_PATH,
        data_only=True,
        read_only=True
    )

    sheet = workbook["Interview Dataset"]

    results = []
    correct = {component: 0 for component in COMPONENTS}
    totals = {component: 0 for component in COMPONENTS}

    for row_number, row in enumerate(
        sheet.iter_rows(min_row=2, values_only=True),
        start=2
    ):
        # Skip empty or malformed spreadsheet rows.
        if len(row) < 6 or not any(
            value is not None for value in row
        ):
            continue

        question, answer = row[0], row[1]
        expected_scores = row[2:6]

        # Skip incomplete examples or invalid labels.
        if (
            not question
            or not answer
            or any(
                score not in (0, 1, 0.0, 1.0)
                for score in expected_scores
            )
        ):
            continue

        print(f"\nEvaluating example {len(results) + 1}...")

        try:
            prediction = evaluate_interview(question, answer)

            result_row = {
                "row": row_number,
                "question": question,
                "answer": answer,
                "feedback": prediction["feedback"],
                "error": ""
            }

            for component, expected in zip(
                COMPONENTS, expected_scores
            ):
                actual = prediction[component]
                expected = int(expected)

                result_row[f"expected_{component}"] = expected
                result_row[f"predicted_{component}"] = actual

                totals[component] += 1

                if actual == expected:
                    correct[component] += 1

            results.append(result_row)

            print(f"Expected: {[int(x) for x in expected_scores]}")
            print(
                f"Predicted: "
                f"{[prediction[c] for c in COMPONENTS]}"
            )

        except Exception as error:
            print(f"Error on spreadsheet row {row_number}: {error}")

            results.append({
                "row": row_number,
                "question": question,
                "answer": answer,
                "feedback": "",
                "error": str(error)
            })

    workbook.close()

    # Save individual predictions.
    if results:
        fieldnames = list(results[0].keys())

        with open(
            OUTPUT_PATH,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )
            writer.writeheader()
            writer.writerows(results)

    successful = sum(
        1 for result in results if not result["error"]
    )
    failed = sum(
        1 for result in results if result["error"]
    )

    print("\n========== BASELINE RESULTS ==========")
    print(f"Examples successfully evaluated: {successful}")
    print(f"Examples with errors: {failed}")

    total_correct = sum(correct.values())
    total_predictions = sum(totals.values())

    for component in COMPONENTS:
        if totals[component]:
            accuracy = (
                correct[component] / totals[component]
            ) * 100

            print(
                f"{component.capitalize()} accuracy: "
                f"{correct[component]}/{totals[component]} "
                f"({accuracy:.2f}%)"
            )

    if total_predictions:
        overall_accuracy = (
            total_correct / total_predictions
        ) * 100

        print(
            f"\nOverall accuracy: "
            f"{total_correct}/{total_predictions} "
            f"({overall_accuracy:.2f}%)"
        )

    print(f"\nDetailed results saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
