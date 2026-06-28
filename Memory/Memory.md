# Shared Memory — Adaptive Language Tutoring System

> **Disclaimer**: This is an internship project meant for upskilling. All learner data is simulated.

---

## 1. CEFR Level Descriptors (Skill-Specific)

### Grammar
| Level | Can-Do Descriptors |
|-------|-------------------|
| A1 | Use basic sentence structures (SVO), present simple, articles |
| A2 | Use past simple, future with "going to", comparatives, basic prepositions |
| B1 | Use conditionals (Type 1-2), passive voice, present perfect, relative clauses |
| B2 | Use conditionals (Type 3), reported speech, complex tenses, subjunctive |
| C1 | Use advanced clause structures, inversion, cleft sentences, mixed conditionals |
| C2 | Use all structures flexibly; self-correct rare errors automatically |

### Vocabulary
| Level | Active Vocabulary Size | Descriptors |
|-------|----------------------|-------------|
| A1 | ~500 words | Basic everyday words, numbers, colors, family |
| A2 | ~1,000 words | Common verbs, adjectives, daily routines, travel |
| B1 | ~2,500 words | Abstract concepts, opinions, work-related terms |
| B2 | ~5,000 words | Idiomatic expressions, academic vocabulary, nuance |
| C1 | ~8,000 words | Specialized vocabulary, collocations, register awareness |
| C2 | ~12,000+ words | Near-native range, rare words, etymological awareness |

### Reading
| Level | Text Types | Speed (wpm) |
|-------|-----------|-------------|
| A1 | Signs, simple forms, very short texts | 60–80 |
| A2 | Short emails, menus, simple stories | 80–120 |
| B1 | Articles, simple reports, narratives | 120–180 |
| B2 | News articles, opinion pieces, academic texts | 180–250 |
| C1 | Complex articles, literary texts, technical docs | 250–350 |
| C2 | Any text including abstract, archaic, or specialized | 350+ |

### Listening
| Level | Audio Types |
|-------|------------|
| A1 | Slow, clearly articulated single sentences |
| A2 | Short conversations on familiar topics, clear pronunciation |
| B1 | Standard dialogues, announcements, radio at moderate speed |
| B2 | Natural-speed conversations, lectures, TV programs |
| C1 | Fast speech, accented speakers, implied meaning |
| C2 | Any spoken language, including slang and dialectal variation |

### Writing
| Level | Text Types |
|-------|-----------|
| A1 | Forms, postcards, simple sentences |
| A2 | Short messages, simple descriptions, basic emails |
| B1 | Emails, short essays, summaries, personal narratives |
| B2 | Reports, essays with arguments, formal correspondence |
| C1 | Well-structured essays, professional documents, creative writing |
| C2 | Any written form with precision, style, and register control |

### Speaking
| Level | Interaction Types |
|-------|------------------|
| A1 | Rehearsed phrases, basic introductions, very simple exchanges |
| A2 | Simple conversations about familiar topics, ordering food, directions |
| B1 | Sustained conversations, express opinions, describe experiences |
| B2 | Fluent discussions, debates, presentations, negotiation |
| C1 | Complex discussions, nuanced arguments, spontaneous speeches |
| C2 | Near-native fluency, humor, persuasion, any social register |

---

## 2. CEFR Numeric Score Mapping

| CEFR Level | Score Range | Midpoint |
|-----------|------------|----------|
| A1 | 0.00–0.17 | 0.08 |
| A2 | 0.17–0.33 | 0.25 |
| B1 | 0.33–0.50 | 0.42 |
| B2 | 0.50–0.67 | 0.58 |
| C1 | 0.67–0.83 | 0.75 |
| C2 | 0.83–1.00 | 0.92 |

---

## 3. Adaptation Rules

### Difficulty Adjustment
- **Decrease difficulty** if error rate > 60% for 3+ consecutive exercises
- **Increase difficulty** if accuracy > 85% for 4+ consecutive exercises
- **Difficulty step size**: ±0.10 per adjustment (on 0.0–1.0 scale)
- **Minimum difficulty**: 0.20 (never drop below to avoid trivial exercises)
- **Maximum difficulty**: 0.95 (keep learner challenged but not overwhelmed)

### Mastery Thresholds
| Mastery Level | Score Range | Action |
|--------------|------------|--------|
| Not started | 0.00 | Schedule lesson |
| Developing | 0.01–0.49 | Continue practice; do not advance |
| Proficient | 0.50–0.79 | May advance; schedule spaced review |
| Mastered | 0.80–1.00 | Advance; schedule maintenance review |

### Spaced Repetition (SM-2 Algorithm)
Interval progression for correctly answered items:
1. First review: 1 day
2. Second review: 3 days
3. Third review: 7 days
4. Fourth review: 14 days
5. Fifth review: 30 days
6. Subsequent: previous interval × 2.0

For incorrectly answered items: reset interval to 1 day.

---

## 4. Common Native Language Interference Patterns

| Native Language | Common English Errors |
|----------------|----------------------|
| Spanish | SV agreement, adjective order, false cognates ("actually"/"actualmente"), no subject pronoun |
| Mandarin | No articles, no plural markers, verb tense confusion, topic-comment structure |
| Arabic | Definiteness errors, verb form after modals, copula omission, relative clause structure |
| Japanese | Article omission, L/R confusion, preposition errors, passive overuse |
| Portuguese | Similar to Spanish + progressive overuse, "do" support errors |
| Korean | Word order (SOV interference), article omission, relative clause structure |
| Hindi | Postposition interference, progressive overuse, code-switching patterns |

---

## 5. Exercise Type Catalog

| Exercise Type | Skills Targeted | CEFR Levels |
|--------------|----------------|-------------|
| Multiple choice | Grammar, Vocabulary, Reading | A1–C2 |
| Fill in the blank | Grammar, Vocabulary | A1–B2 |
| Sentence transformation | Grammar, Writing | A2–C1 |
| Error correction | Grammar, Writing | A2–C2 |
| Reading comprehension | Reading, Vocabulary | A1–C2 |
| Dictation | Listening, Writing | A1–B2 |
| Gap fill (audio) | Listening, Grammar | A2–C1 |
| Paragraph ordering | Writing, Reading | B1–C1 |
| Guided writing | Writing, Grammar | A2–C1 |
| Free writing | Writing | B1–C2 |
| Picture description | Speaking, Vocabulary | A1–B2 |
| Role play prompts | Speaking | A2–C2 |

---

## 6. Learner History Log

Format: `[timestamp] | [learner_id] | [event_type] | [details]`

### Recent Events (Sample)

```
2026-06-15T09:25Z | LRN-2026-00451 | assessment_complete | Overall: B1, Weakest: writing (A2), grammar (A2)
2026-06-15T09:26Z | LRN-2026-00451 | plan_generated | PLAN-20260615-001, 5 lessons, target B2, est. 40h
2026-06-15T10:00Z | LRN-2026-00451 | lesson_complete | L001 conditional_sentences, accuracy 60%, mastery 0.20→0.45
2026-06-15T10:30Z | LRN-2026-00451 | lesson_complete | L002 passive_voice, accuracy 73%, mastery 0.25→0.52
```

---

## 7. Session Limits

- **Max continuous session**: 60 minutes (warn at 45 min)
- **Recommended daily study**: 30–60 minutes
- **Min exercises per lesson**: 8
- **Max exercises per lesson**: 25
- **Break suggestion threshold**: 45 minutes without pause
