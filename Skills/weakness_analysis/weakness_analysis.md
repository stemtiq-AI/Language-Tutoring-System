# Skill: Weakness Analysis

> **Disclaimer**: This is an internship project meant for upskilling.

---

## Purpose

Analyze a learner's assessment responses to identify specific weak topics, error patterns, and native language (L1) interference — going beyond overall CEFR scores to pinpoint exactly what the learner needs to work on.

## When to Use

Agent 1 (Learner Assessment) invokes this skill after scoring all assessment questions to produce the `identified_weak_topics`, `strengths`, and `native_language_interference` fields of the `LearnerProfile`.

## Analysis Pipeline

```
Assessment Results (per-question scores + error types)
    │
    ▼
[1] Topic-Level Aggregation — group questions by sub-topic, compute per-topic error rate
    │
    ▼
[2] Error Pattern Detection — classify errors by type (tense, agreement, word order, etc.)
    │
    ▼
[3] L1 Interference Detection — match error patterns against known L1 interference catalog
    │
    ▼
[4] Strength Identification — find topics with accuracy ≥ 80%
    │
    ▼
[5] Priority Ranking — rank weaknesses by gap-to-target and error rate
    │
    ▼
Weakness Profile
```

## Error Classification Taxonomy

| Error Category | Subcategories | Example |
|---------------|---------------|---------|
| **Tense** | Wrong tense, aspect confusion, tense sequence | "If I will go" → "If I go" |
| **Agreement** | Subject-verb, pronoun-antecedent, number | "He don't know" → "He doesn't know" |
| **Word Order** | SVO violation, adjective placement, adverb position | "I very much like it" → "I like it very much" |
| **Articles** | Missing, unnecessary, wrong choice (a/an/the) | "I go to the school" → "I go to school" |
| **Vocabulary** | Wrong word, false cognate, collocation error | "make homework" → "do homework" |
| **Preposition** | Wrong preposition, missing, unnecessary | "depend of" → "depend on" |
| **Spelling** | Orthographic errors | "accomodation" → "accommodation" |
| **Coherence** | Missing connectors, illogical sequence | Missing "however" between contrasting ideas |

## L1 Interference Catalog

The skill maintains a catalog of common interference patterns by native language. When errors match a known L1 pattern, the system flags it so the curriculum planner can include L1-specific remediation exercises.

### Detection Logic

```python
for error in learner_errors:
    for pattern in L1_CATALOG[learner_native_language]:
        if error.matches(pattern):
            flag_as_l1_interference(error, pattern)
```

## Weakness Ranking Formula

```
weakness_priority = gap_weight × gap_to_target + error_weight × error_rate

Where:
  gap_weight = 0.60 (how far behind the target CEFR level)
  error_weight = 0.40 (how many errors in this area)
  gap_to_target = target_cefr_index - current_cefr_index (0–5 scale)
  error_rate = incorrect / total for this topic (0.0–1.0)
```

### Priority Labels
| Score | Priority |
|-------|----------|
| ≥ 1.5 | CRITICAL |
| 1.0–1.49 | HIGH |
| 0.5–0.99 | MODERATE |
| < 0.5 | MAINTAIN |

## Output Fields

The skill produces three arrays for the `LearnerProfile`:

1. **identified_weak_topics**: Top 5 topics sorted by error rate descending
2. **strengths**: Topics with accuracy ≥ 80%
3. **native_language_interference**: List of detected L1 interference patterns with descriptions
