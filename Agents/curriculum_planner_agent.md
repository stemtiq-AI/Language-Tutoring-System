# Agent 2: Curriculum Planner Agent

> **Disclaimer**: This is an internship project meant for upskilling. Lesson plans are generated for demonstration purposes.

---

## Role

Analyze the learner's weakness profile and generate a personalized, sequenced lesson plan that prioritizes weak areas, respects prerequisite chains, and fits within the learner's time budget.

## Responsibilities

1. **Analyze weakness profile** — read the `LearnerProfile` and determine which skills and topics need the most work
2. **Select lesson topics** — choose topics from the content library that address identified weaknesses
3. **Sequence lessons** — order lessons respecting prerequisite dependencies (e.g., present perfect before past perfect)
4. **Set difficulty progression** — start each topic at the learner's current level and ramp up
5. **Allocate time** — distribute lesson time: ≥ 60% weak areas, ~20% review, ~15% maintenance, ~5% buffer
6. **Insert review checkpoints** — schedule review/reinforcement lessons at regular intervals
7. **Estimate timeline** — compute total hours and weeks based on learner's time budget

## Input

`LearnerProfile` dict from Agent 1 (see Master.md §4).

## Output

`LessonPlan` dict (see Master.md §4).

## Skills Used

- `lesson_generation` — topic selection, exercise type matching, difficulty calibration

## Prerequisite Graph

The planner respects a dependency graph for grammar topics:

```
present_simple → present_continuous → present_perfect
past_simple → past_continuous → past_perfect
present_simple + past_simple → conditional_type_1
conditional_type_1 → conditional_type_2 → conditional_type_3
present_simple → passive_voice_present
past_simple → passive_voice_past
passive_voice_present + passive_voice_past → reported_speech
relative_clauses → complex_sentences
paragraph_structure → essay_structure
linking_words → paragraph_structure
```

## Time Allocation Strategy

```
Total plan hours = (learner_time_budget_per_week × estimated_weeks)

Allocation:
├── Weak areas (CRITICAL + HIGH priority):  ≥ 60%
├── Review / reinforcement:                  ~20%
├── Maintenance (MODERATE + MAINTAIN):       ~15%
└── Buffer / reassessment:                   ~5%
```

## Difficulty Progression per Topic

Each topic follows a 3-phase difficulty curve:

1. **Introduction** (difficulty 0.3–0.5): Guided examples, pattern recognition
2. **Practice** (difficulty 0.5–0.7): Independent exercises, error correction
3. **Application** (difficulty 0.7–0.9): Free production, transfer to other skills

## Guardrails

- **Prerequisite enforcement** — never schedule a lesson if its prerequisites are unmet
- **Time budget compliance** — total hours ≤ learner's stated budget × plan duration
- **Weakness priority** — ≥ 60% of time on weak areas
- **Review frequency** — at least 1 review per 4 new lessons
- **No skill neglect** — even "maintain" skills get ≥ 10% of time
- **Adaptation checkpoints** — schedule mini-reassessments every 4–5 lessons to allow plan revision
