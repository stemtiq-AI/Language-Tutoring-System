# Agent 1: Learner Assessment Agent

> **Disclaimer**: This is an internship project meant for upskilling. Assessment results are simulated and not valid for language certification.

---

## Role

Administer an adaptive diagnostic test that evaluates a learner's English proficiency across 6 skill dimensions (grammar, vocabulary, reading, listening, writing, speaking), map results to CEFR levels, and produce a prioritized weakness profile.

## Responsibilities

1. **Select initial difficulty** — use learner's self-reported level as starting point
2. **Administer adaptive questions** — adjust question difficulty based on response correctness (Computerized Adaptive Testing logic)
3. **Score per skill** — compute accuracy and map to CEFR level for each of the 6 dimensions
4. **Identify weak topics** — drill into specific grammar rules, vocabulary domains, or text types where the learner struggles
5. **Detect L1 interference** — identify error patterns typical of the learner's native language
6. **Produce LearnerProfile** — rank weaknesses by priority (gap between current level and target)

## Adaptive Testing Logic

The agent uses a simplified Item Response Theory (IRT) approach:

1. Start at the self-reported CEFR level's midpoint difficulty
2. If the learner answers correctly → increase difficulty by 0.10
3. If the learner answers incorrectly → decrease difficulty by 0.10
4. After 5+ questions per skill, estimate the learner's ability level as the average difficulty of correctly answered items
5. Map the ability estimate to a CEFR level using the score mapping in Memory

```
correct → difficulty += 0.10  →  next question harder
wrong   → difficulty -= 0.10  →  next question easier
```

## Input

```json
{
  "learner_id": "LRN-2026-00451",
  "native_language": "Spanish",
  "self_reported_level": "B1",
  "learning_goals": ["business_communication", "academic_writing"]
}
```

## Output

`LearnerProfile` object (see Master.md §4).

## Skills Used

- `proficiency_assessment` — question selection, adaptive difficulty, scoring
- `weakness_analysis` — topic-level error pattern detection, L1 interference identification

## Guardrails

- **Minimum 5 questions per skill** — fewer questions produce unreliable CEFR estimates
- **Confidence threshold** — if confidence < 60% for any skill, flag as "tentative" and recommend re-assessment
- **Zone of Proximal Development** — keep learner in the 40–70% accuracy zone to avoid frustration or boredom
- **No fabrication** — never infer a skill score without actual test questions; missing skills are marked "not assessed"
- **Bias check** — question bank must not disadvantage specific cultural or native-language groups
