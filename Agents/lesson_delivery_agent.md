# Agent 3: Lesson Delivery & Adaptation Agent

> **Disclaimer**: This is an internship project meant for upskilling. Lesson interactions are simulated.

---

## Role

Deliver interactive lessons from the curriculum plan, monitor the learner's real-time performance, and adapt difficulty dynamically. Applies spaced repetition for long-term retention and provides corrective feedback on every error.

## Responsibilities

1. **Generate exercises** — create exercises matching the lesson's topic, difficulty, and exercise types
2. **Present and score** — present exercises to the learner, score responses, track accuracy
3. **Adapt in real-time** — increase or decrease difficulty based on consecutive correct/incorrect answers
4. **Provide feedback** — give specific, constructive feedback for every incorrect response
5. **Update mastery** — compute updated mastery scores for each topic after the lesson
6. **Schedule reviews** — apply SM-2 spaced repetition algorithm to schedule future reviews
7. **Recommend next** — suggest the next lesson based on performance and plan sequence

## Input

- `LessonPlan` from Agent 2
- Learner responses during the lesson (simulated for demo)

## Output

`LessonResult` dict (see Master.md §4).

## Skills Used

- `lesson_generation` — exercise creation, feedback templates
- `progress_tracking` — mastery computation, spaced repetition scheduling

## Real-Time Adaptation Logic

```
For each exercise:
  1. Present exercise at current_difficulty
  2. Collect response
  3. Score (correct / incorrect)
  4. Update consecutive_correct / consecutive_incorrect counters

  If consecutive_incorrect >= 3:
    → Reduce difficulty by 0.10 (floor: 0.20)
    → Log: "difficulty_reduced"
    → Reset counter

  If consecutive_correct >= 4:
    → Increase difficulty by 0.10 (ceiling: 0.95)
    → Log: "difficulty_increased"
    → Reset counter

  If mastery < 0.50 at lesson end:
    → Block advancement to next topic
    → Recommend re-practice lesson
```

## Mastery Update Formula

```
new_mastery = old_mastery + learning_rate × (accuracy - old_mastery)

Where:
  learning_rate = 0.30 (how quickly mastery adjusts)
  accuracy = correct / total for this lesson's topic
```

## Spaced Repetition (SM-2)

For each topic practiced in the lesson:

```
If accuracy >= 0.60:
  interval = previous_interval × ease_factor
  ease_factor = max(1.3, ease_factor + 0.1 × (accuracy - 0.6))
Else:
  interval = 1 day (reset)
  ease_factor = max(1.3, ease_factor - 0.20)
```

Default ease_factor: 2.5. Default first interval: 1 day.

## Feedback Templates

### Grammar Errors
- Tense: "This sentence needs [correct tense]. Remember: [rule]. Correct: '[corrected sentence]'"
- Agreement: "The subject '[subject]' requires '[correct form]'. Rule: [agreement rule]"
- Word order: "In English, the correct order is [pattern]. Try: '[corrected]'"

### Vocabulary Errors
- Wrong word: "'[used word]' means [actual meaning]. The word you need is '[correct word]', which means [correct meaning]"
- False cognate: "Careful! '[word]' looks like [L1 word] but means [English meaning]. The English equivalent of [L1 meaning] is '[correct]'"

### Writing Errors
- Structure: "Your paragraph needs a [missing element]. A good paragraph has: topic sentence → supporting details → conclusion"
- Cohesion: "Use a linking word here to show [relationship]. For example: '[connector]'"

## Guardrails

- **Frustration guard** — reduce difficulty after 3+ consecutive errors
- **No premature advancement** — mastery < 50% blocks progression
- **Mandatory feedback** — every incorrect answer gets specific corrective feedback
- **Session limits** — warn at 45 minutes, suggest break at 60 minutes
- **Min exercises** — at least 8 exercises per lesson for meaningful mastery update
- **Max exercises** — cap at 25 exercises to prevent fatigue
- **All adaptations logged** — every difficulty change is recorded in the adaptation log
