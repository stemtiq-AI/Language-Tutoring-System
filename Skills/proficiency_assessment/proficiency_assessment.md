# Skill: Proficiency Assessment

> **Disclaimer**: This is an internship project meant for upskilling. Not a certified proficiency test.

---

## Purpose

Administer Computerized Adaptive Testing (CAT) to estimate a learner's CEFR level per skill dimension. Uses simplified Item Response Theory (IRT) to select questions at the right difficulty and converge on an ability estimate.

## When to Use

Agent 1 (Learner Assessment) invokes this skill at initial registration and at periodic reassessment checkpoints.

## Adaptive Testing Algorithm

```
1. Initialize difficulty = midpoint of self-reported CEFR level
2. Select a question at current difficulty from the question bank
3. Present question → collect response
4. If correct: difficulty += 0.10
   If wrong:   difficulty -= 0.10
5. After 5+ questions:
   ability_estimate = mean(difficulty of all correct answers)
   confidence = f(sample_size, response_consistency)
6. Map ability_estimate to CEFR level
7. Repeat until confidence ≥ 0.70 or max 10 questions reached
```

## Question Selection Criteria

- **Difficulty match**: Select questions within ±0.15 of current difficulty target
- **No repeats**: Never present the same question twice in one assessment
- **Skill isolation**: Each question tests primarily one skill dimension
- **Cultural neutrality**: Avoid topics that advantage/disadvantage specific L1 backgrounds
- **Content variety**: Vary question formats within each skill to reduce format bias

## Scoring

### Per-Question Scoring
| Response | Score |
|----------|-------|
| Correct | 1.0 |
| Partially correct (writing/speaking) | 0.5 |
| Incorrect | 0.0 |
| No response (timeout) | 0.0 |

### Confidence Computation
```
confidence = base + sample_bonus + consistency_bonus

Where:
  base = 0.50
  sample_bonus = (n_questions - 5) × 0.05  (capped at 0.25)
  consistency_bonus = accuracy × 0.20       (capped at 0.20)
```

## CEFR Mapping

| Score Range | CEFR Level |
|-------------|-----------|
| 0.00–0.17 | A1 |
| 0.17–0.33 | A2 |
| 0.33–0.50 | B1 |
| 0.50–0.67 | B2 |
| 0.67–0.83 | C1 |
| 0.83–1.00 | C2 |

## Question Bank Requirements

Each question in the bank must include:
- `question_id`: Unique identifier
- `skill`: Primary skill dimension (grammar, vocabulary, reading, listening, writing, speaking)
- `cefr_level`: Intended CEFR level
- `difficulty`: Numeric difficulty (0.0–1.0)
- `topic`: Specific sub-topic (e.g., "conditional_type_2")
- `format`: Question format (multiple_choice, fill_in_blank, etc.)
- `prompt`: The question text
- `correct_answer`: Expected answer
- `distractors`: Wrong answer options (for MCQ)
- `feedback`: Explanation for the correct answer
