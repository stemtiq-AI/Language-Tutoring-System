# Skill: Progress Tracking

> **Disclaimer**: This is an internship project meant for upskilling.

---

## Purpose

Track learner progress over time, maintain mastery scores per topic, manage spaced repetition schedules, and determine when a learner is ready to advance or needs remediation.

## When to Use

Agent 3 (Lesson Delivery) invokes this skill after each lesson to update the learner's mastery profile and schedule future reviews.

## Mastery Model

### Update Formula (Exponential Moving Average)

```
new_mastery = old_mastery + learning_rate × (accuracy - old_mastery)

Where:
  learning_rate = 0.30
  accuracy = exercises_correct / exercises_total (for this lesson)
```

This formula:
- Moves mastery toward current accuracy but with inertia (doesn't overreact to a single lesson)
- A learning_rate of 0.30 means ~30% of the update comes from the new data, ~70% from history
- Multiple strong performances are needed to reach high mastery (prevents lucky guesses from inflating scores)

### Mastery Levels

| Mastery Score | Level | Action |
|--------------|-------|--------|
| 0.00–0.29 | Not started / Struggling | Cannot advance; recommend re-practice at lower difficulty |
| 0.30–0.49 | Developing | Cannot advance; continue practice at current difficulty |
| 0.50–0.69 | Proficient | May advance; schedule spaced review |
| 0.70–0.89 | Strong | Advance; schedule maintenance review |
| 0.90–1.00 | Mastered | Advance; long-interval maintenance only |

## Spaced Repetition (SM-2 Algorithm)

The SM-2 algorithm schedules review sessions at increasing intervals to optimize long-term retention.

### Algorithm

```python
def compute_next_review(accuracy, current_interval, ease_factor):
    if accuracy >= 0.60:  # Successful review
        if current_interval == 0:
            new_interval = 1  # 1 day
        elif current_interval == 1:
            new_interval = 3  # 3 days
        else:
            new_interval = current_interval * ease_factor

        # Update ease factor
        ease_factor = max(1.3, ease_factor + 0.1 * (accuracy - 0.6))
    else:  # Failed review
        new_interval = 1  # Reset to 1 day
        ease_factor = max(1.3, ease_factor - 0.20)

    return new_interval, ease_factor
```

### Interval Progression (at default ease 2.5)

| Review # | Interval | Cumulative |
|---------|----------|------------|
| 1 | 1 day | Day 1 |
| 2 | 3 days | Day 4 |
| 3 | 7 days | Day 11 |
| 4 | 18 days | Day 29 |
| 5 | 45 days | Day 74 |

### Review Queue Management

Each learner has a review queue — a list of topics sorted by next review date. When a learning session starts:

1. Check if any topics are overdue for review
2. Present overdue reviews before new lessons
3. After each review, update the interval and ease factor
4. If the learner fails a review, reset interval and flag for upcoming lesson plan

## Progress Dashboard Data

The skill maintains data for a learner progress dashboard:

```json
{
  "learner_id": "LRN-2026-00451",
  "overall_progress": {
    "lessons_completed": 4,
    "lessons_total": 12,
    "percent_complete": 33,
    "hours_studied": 2.5,
    "streak_days": 3
  },
  "skill_progress": {
    "grammar": {"start": 0.45, "current": 0.55, "target": 0.67, "trend": "improving"},
    "writing": {"start": 0.40, "current": 0.48, "target": 0.67, "trend": "improving"},
    "listening": {"start": 0.58, "current": 0.60, "target": 0.67, "trend": "stable"},
    "vocabulary": {"start": 0.62, "current": 0.64, "target": 0.67, "trend": "stable"},
    "reading": {"start": 0.78, "current": 0.78, "target": 0.67, "trend": "maintained"},
    "speaking": {"start": 0.55, "current": 0.57, "target": 0.67, "trend": "improving"}
  },
  "upcoming_reviews": [
    {"topic": "conditional_type_2", "due": "2026-06-16", "priority": "high"},
    {"topic": "passive_voice", "due": "2026-06-18", "priority": "medium"}
  ]
}
```

## Advancement Decision Logic

```
If mastery >= 0.50 AND lesson_accuracy >= 0.50:
    → Allow advancement to next lesson
    → Schedule spaced review for current topic

If mastery < 0.50 OR lesson_accuracy < 0.40:
    → Block advancement
    → Recommend re-practice at reduced difficulty
    → Notify curriculum planner for potential plan revision

If mastery >= 0.80:
    → Mark topic as "strong"
    → Reduce review frequency
    → Consider skipping related easier topics in the plan
```
