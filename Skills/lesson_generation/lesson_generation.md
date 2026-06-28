# Skill: Lesson Generation

> **Disclaimer**: This is an internship project meant for upskilling.

---

## Purpose

Generate personalized lesson content — exercises, prompts, and feedback — tailored to a specific topic, difficulty level, and learner profile. Used by both Agent 2 (for planning) and Agent 3 (for delivery).

## When to Use

- **Agent 2 (Curriculum Planner)**: To select appropriate lesson topics and estimate lesson parameters
- **Agent 3 (Lesson Delivery)**: To generate actual exercise content at the correct difficulty

## Exercise Generation Pipeline

```
Lesson Parameters (topic, difficulty, skill, exercise_types)
    │
    ▼
[1] Select Template — choose exercise template matching topic + type
    │
    ▼
[2] Calibrate Difficulty — adjust content complexity to target difficulty
    │
    ▼
[3] Generate Content — fill template with topic-appropriate language items
    │
    ▼
[4] Create Distractors — generate plausible wrong answers (for MCQ)
    │
    ▼
[5] Write Feedback — prepare corrective feedback for each possible error
    │
    ▼
Exercise ready for delivery
```

## Exercise Types and Templates

### Fill in the Blank
```json
{
  "type": "fill_in_blank",
  "prompt": "If I ___ (know) the answer, I would tell you.",
  "correct_answer": "knew",
  "hint": "Type 2 conditional — use past simple",
  "difficulty_factors": ["verb form", "tense selection", "context clues"]
}
```

### Multiple Choice
```json
{
  "type": "multiple_choice",
  "prompt": "Choose the correct word: The report ___ by the committee yesterday.",
  "options": ["was written", "has written", "is written", "wrote"],
  "correct_answer": "was written",
  "difficulty_factors": ["number of plausible distractors", "tense similarity"]
}
```

### Sentence Transformation
```json
{
  "type": "sentence_transformation",
  "prompt": "Rewrite in passive voice: 'The team completed the project.'",
  "correct_answer": "The project was completed by the team.",
  "partial_credit_answers": ["The project was completed."],
  "difficulty_factors": ["sentence complexity", "agent retention"]
}
```

### Error Correction
```json
{
  "type": "error_correction",
  "prompt": "Find and correct the error: 'She don't like coffee.'",
  "correct_answer": "She doesn't like coffee.",
  "error_location": "don't",
  "error_type": "agreement",
  "difficulty_factors": ["error subtlety", "number of potential error sites"]
}
```

### Guided Writing
```json
{
  "type": "guided_writing",
  "prompt": "Write a paragraph about your favorite hobby. Include: topic sentence, 2 supporting details, a conclusion.",
  "scoring_rubric": {
    "topic_sentence": 2,
    "supporting_details": 3,
    "conclusion": 2,
    "grammar": 2,
    "coherence": 1
  },
  "max_words": 100
}
```

## Difficulty Calibration

| Difficulty Range | Content Characteristics |
|-----------------|------------------------|
| 0.20–0.40 | Simple vocabulary, short sentences, clear context clues, obvious answers |
| 0.40–0.60 | Mixed vocabulary, compound sentences, some ambiguity, plausible distractors |
| 0.60–0.80 | Academic vocabulary, complex sentences, subtle distinctions, multiple valid forms |
| 0.80–0.95 | Advanced/idiomatic language, nested clauses, register awareness, nuanced meaning |

## Distractor Generation Rules

Good distractors should:
1. Be grammatically plausible (not obviously wrong)
2. Target common learner errors for the given L1 background
3. Test the specific skill being assessed (not trick the learner)
4. Be approximately the same length as the correct answer
5. Not contain clues that eliminate them (e.g., article agreement)

## Feedback Requirements

Every exercise must have pre-generated feedback covering:
- **Correct response**: Brief positive reinforcement + rule reminder
- **Each common error**: Specific explanation of what went wrong + correct form + rule
- **Generic fallback**: Used when the error doesn't match any predicted pattern
