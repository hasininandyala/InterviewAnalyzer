# Model Documentation

## Model Information
- **Model:** Qwen2.5 3B
- **Runtime:** Ollama
- **Evaluation dataset:** 52 labeled interview answers
- **Output format:** Structured JSON
- **Evaluation components:** Situation, Task, Action, Result
- **Scoring:** Binary scores (0 or 1) for each STAR component

## Evaluation Results

The model was evaluated on 52 labeled interview answers, producing 208 individual STAR component predictions.

| Component | Accuracy |
|---|---:|
| Situation | 75.00% |
| Task | 69.23% |
| Action | 84.62% |
| Result | 82.69% |
| **Overall** | **77.88%** |

All 52 examples were successfully evaluated, with zero evaluation errors.

## Improvements

The system prompt was revised to clarify the definitions of Situation, Task, Action, and Result.

The revised prompt improved overall accuracy from 68.27% to 77.88%, with the largest improvement in Task recognition.

## Limitations

- The model can miss implied or briefly stated responsibilities.
- Short answers may not provide enough context to identify every STAR component.
- The model may confuse a person's responsibility with an action they actually performed.
- The model can occasionally identify context or outcomes that do not match the dataset's labels.
- Results depend on the consistency and quality of the training/evaluation labels.
- Evaluation on 52 examples does not establish performance on all interview answers.

## Future Improvements

- Expand the labeled evaluation dataset.
- Review labeling guidelines for consistency.
- Test additional interview questions and answer styles.
- Continue improving prompt instructions based on observed errors.
- Evaluate performance through Flask integration and real recorded interview responses.