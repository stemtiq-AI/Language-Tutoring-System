# Adaptive Language Tutoring Multi-Agent System — Master Document

> **Disclaimer**: This is an internship project meant for upskilling in agentic AI. It uses simulated learner interactions and does not replace qualified language instruction. Not intended for credentialed language certification.

---

## 1. Purpose & Context

This system provides **personalized language tutoring** by combining diagnostic assessment, adaptive curriculum planning, and real-time lesson delivery. Three specialized agents work together to identify a learner's weak points across language skill dimensions and generate a tailored lesson path that evolves as the learner progresses.

**Domain**: Education — Second Language Acquisition (SLA)  
**Target Users**: Students learning agentic AI architecture  
**Scope**: English as a Second Language (ESL) tutoring across CEFR levels A1–C2

### The Problem

Traditional language courses follow a fixed syllabus — every student gets the same lessons in the same order. But learners have vastly different profiles: one might excel at reading comprehension but struggle with verb tenses; another might have strong grammar but weak listening skills. A fixed path wastes time on topics already mastered and under-serves actual weak points.

### The Solution

An agentic pipeline that:

1. **Diagnoses** the learner's current proficiency across 6 skill dimensions using adaptive testing
2. **Plans** a personalized lesson sequence that prioritizes weak areas while maintaining strengths
3. **Delivers** lessons that adjust difficulty in real-time based on learner responses, using spaced repetition and scaffolded complexity

### CEFR Framework

The Common European Framework of Reference for Languages (CEFR) defines 6 proficiency levels:

| Level | Label | Description |
|-------|-------|-------------|
| A1 | Beginner | Can understand and use basic phrases |
| A2 | Elementary | Can communicate in simple, routine tasks |
| B1 | Intermediate | Can deal with most situations while traveling |
| B2 | Upper Intermediate | Can interact with fluency and spontaneity |
| C1 | Advanced | Can use language flexibly for social, academic, and professional purposes |
| C2 | Mastery | Can understand virtually everything heard or read |

---

## 2. System Architecture

```
┌───────────────────────────────────────────────────────────────────────┐
│                      ORCHESTRATOR (main.py)                           │
│    Receives learner → assesses → plans curriculum → delivers lessons  │
└──────────┬────────────────────────┬────────────────────┬──────────────┘
           │                        │                    │
           ▼                        ▼                    ▼
┌────────────────────┐  ┌────────────────────────┐  ┌──────────────────────┐
│  Agent 1:          │  │  Agent 2:              │  │  Agent 3:            │
│  Learner           │  │  Curriculum            │  │  Lesson Delivery     │
│  Assessment        │  │  Planner               │  │  & Adaptation        │
│                    │  │                        │  │                      │
│ - Administers      │  │ - Analyzes weakness    │  │ - Generates lesson   │
│   diagnostic test  │  │   profile              │  │   content            │
│ - Scores 6 skill   │  │ - Selects topics &     │  │ - Presents exercises │
│   dimensions       │  │   sequences lessons    │  │ - Monitors responses │
│ - Maps to CEFR     │  │ - Sets difficulty      │  │ - Adapts difficulty  │
│ - Identifies weak  │  │   progression          │  │   in real-time       │
│   points           │  │ - Estimates time       │  │ - Applies spaced     │
│                    │  │                        │  │   repetition         │
└────────────────────┘  └────────────────────────┘  └──────────────────────┘
           │                        │                    │
           ▼                        ▼                    ▼
┌───────────────────────────────────────────────────────────────────────┐
│                           SHARED MEMORY                               │
│  - CEFR skill descriptors   - Learner profiles & history              │
│  - Question bank metadata   - Lesson templates & content library      │
│  - Spaced repetition state  - Adaptation rules & thresholds           │
└───────────────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Input**: New or returning learner profile (native language, target level, learning goals, time budget)
2. **Agent 1** administers an adaptive diagnostic test → outputs `LearnerProfile` with per-skill CEFR scores and identified weak points
3. **Agent 2** analyzes the profile and generates a `LessonPlan` — an ordered sequence of lessons targeting weak areas with appropriate difficulty progression
4. **Agent 3** delivers the first lesson(s), tracks responses, and outputs a `LessonResult` with updated mastery scores and adaptation decisions

### Feedback Loop

After each lesson, Agent 3's `LessonResult` updates the learner's profile in shared memory. On subsequent runs, Agent 1 can re-assess (abbreviated) and Agent 2 can re-plan based on actual progress. This creates a continuous improvement cycle.

---

## 3. Agent Definitions

### Agent 1: Learner Assessment Agent

| Field | Value |
|-------|-------|
| **Role** | Administer adaptive diagnostic assessment across 6 skill dimensions and produce a CEFR-aligned learner profile |
| **Input** | Learner registration data (native language, self-reported level, goals) + test responses |
| **Output** | `LearnerProfile` with per-skill CEFR scores, weakness ranking, and confidence intervals |
| **Skills Used** | `proficiency_assessment`, `weakness_analysis` |
| **Guardrails** | Must use at least 5 questions per skill dimension; must not assign a CEFR level with confidence < 60%; must flag inconclusive results for human review |

### Agent 2: Curriculum Planner Agent

| Field | Value |
|-------|-------|
| **Role** | Generate a personalized, sequenced lesson plan that prioritizes weak areas while maintaining strengths |
| **Input** | `LearnerProfile` from Agent 1 |
| **Output** | `LessonPlan` — ordered list of lessons with topics, difficulty, estimated duration, and learning objectives |
| **Skills Used** | `lesson_generation` |
| **Guardrails** | Must allocate ≥ 60% of lesson time to weak areas; must not skip prerequisite topics; total plan must respect learner's stated time budget; must include review/reinforcement lessons |

### Agent 3: Lesson Delivery & Adaptation Agent

| Field | Value |
|-------|-------|
| **Role** | Deliver interactive lessons, monitor learner performance in real-time, and adapt difficulty dynamically |
| **Input** | `LessonPlan` from Agent 2 + learner responses during the lesson |
| **Output** | `LessonResult` — exercise outcomes, updated mastery scores, adaptation log, spaced repetition schedule |
| **Skills Used** | `lesson_generation`, `progress_tracking` |
| **Guardrails** | Must reduce difficulty if error rate > 60% for 3+ consecutive exercises; must not advance to next topic if mastery < 50%; must provide corrective feedback for every error; must log all adaptations |

---

## 4. Data Schema

### Learner Registration (Input)

```json
{
  "learner_id": "LRN-2026-00451",
  "name": "Maria Garcia",
  "native_language": "Spanish",
  "target_language": "English",
  "self_reported_level": "B1",
  "learning_goals": ["business_communication", "academic_writing"],
  "time_budget_hours_per_week": 5,
  "preferred_learning_style": "visual",
  "registered_at": "2026-06-15T09:00:00Z"
}
```

### LearnerProfile (Agent 1 → Agent 2)

```json
{
  "learner_id": "LRN-2026-00451",
  "assessment_id": "ASSESS-20260615-001",
  "assessed_at": "2026-06-15T09:25:00Z",
  "overall_cefr_level": "B1",
  "skill_scores": {
    "grammar": {"cefr": "A2", "score": 0.45, "confidence": 0.82},
    "vocabulary": {"cefr": "B1", "score": 0.62, "confidence": 0.88},
    "reading": {"cefr": "B2", "score": 0.78, "confidence": 0.91},
    "listening": {"cefr": "B1", "score": 0.58, "confidence": 0.75},
    "writing": {"cefr": "A2", "score": 0.40, "confidence": 0.79},
    "speaking": {"cefr": "B1", "score": 0.55, "confidence": 0.70}
  },
  "weakness_ranking": [
    {"skill": "writing", "gap_to_target": 2, "priority": "CRITICAL"},
    {"skill": "grammar", "gap_to_target": 2, "priority": "CRITICAL"},
    {"skill": "speaking", "gap_to_target": 1, "priority": "HIGH"},
    {"skill": "listening", "gap_to_target": 1, "priority": "HIGH"},
    {"skill": "vocabulary", "gap_to_target": 1, "priority": "MODERATE"},
    {"skill": "reading", "gap_to_target": 0, "priority": "MAINTAIN"}
  ],
  "identified_weak_topics": [
    {"topic": "conditional_sentences", "skill": "grammar", "error_rate": 0.80},
    {"topic": "passive_voice", "skill": "grammar", "error_rate": 0.75},
    {"topic": "paragraph_structure", "skill": "writing", "error_rate": 0.70},
    {"topic": "linking_words", "skill": "writing", "error_rate": 0.65},
    {"topic": "fast_speech_reduction", "skill": "listening", "error_rate": 0.60}
  ],
  "strengths": [
    {"topic": "reading_comprehension", "skill": "reading", "accuracy": 0.85},
    {"topic": "basic_vocabulary", "skill": "vocabulary", "accuracy": 0.80}
  ],
  "native_language_interference": [
    "Subject-verb agreement errors (Spanish pattern transfer)",
    "False cognates (e.g., 'actually' vs 'actualmente')",
    "Adjective placement (post-nominal Spanish pattern)"
  ],
  "questions_administered": 42,
  "test_duration_minutes": 22
}
```

### LessonPlan (Agent 2 → Agent 3)

```json
{
  "plan_id": "PLAN-20260615-001",
  "learner_id": "LRN-2026-00451",
  "created_at": "2026-06-15T09:26:00Z",
  "target_cefr": "B2",
  "estimated_total_hours": 40,
  "estimated_weeks": 8,
  "lessons": [
    {
      "lesson_id": "L001",
      "sequence": 1,
      "topic": "conditional_sentences_type_1_2",
      "skill_focus": "grammar",
      "secondary_skills": ["writing"],
      "cefr_level": "B1",
      "difficulty": 0.55,
      "estimated_minutes": 30,
      "learning_objectives": [
        "Distinguish between Type 1 (real) and Type 2 (unreal) conditionals",
        "Produce correct conditional sentences in writing exercises"
      ],
      "prerequisites": [],
      "exercise_types": ["fill_in_blank", "sentence_transformation", "error_correction"],
      "priority": "CRITICAL"
    },
    {
      "lesson_id": "L002",
      "sequence": 2,
      "topic": "passive_voice_present_past",
      "skill_focus": "grammar",
      "secondary_skills": ["writing", "reading"],
      "cefr_level": "B1",
      "difficulty": 0.50,
      "estimated_minutes": 25,
      "learning_objectives": [
        "Form passive voice in present and past simple tenses",
        "Identify when passive voice is appropriate vs active"
      ],
      "prerequisites": [],
      "exercise_types": ["active_to_passive_conversion", "fill_in_blank", "multiple_choice"],
      "priority": "CRITICAL"
    },
    {
      "lesson_id": "L003",
      "sequence": 3,
      "topic": "paragraph_structure_and_coherence",
      "skill_focus": "writing",
      "secondary_skills": ["grammar", "vocabulary"],
      "cefr_level": "B1",
      "difficulty": 0.60,
      "estimated_minutes": 35,
      "learning_objectives": [
        "Write a paragraph with clear topic sentence, supporting details, and conclusion",
        "Use linking words to create coherent text flow"
      ],
      "prerequisites": ["L001"],
      "exercise_types": ["paragraph_ordering", "guided_writing", "peer_comparison"],
      "priority": "CRITICAL"
    },
    {
      "lesson_id": "L004",
      "sequence": 4,
      "topic": "listening_natural_speech_patterns",
      "skill_focus": "listening",
      "secondary_skills": ["vocabulary", "speaking"],
      "cefr_level": "B1",
      "difficulty": 0.50,
      "estimated_minutes": 25,
      "learning_objectives": [
        "Understand connected speech features (elision, assimilation, weak forms)",
        "Extract key information from natural-speed dialogues"
      ],
      "prerequisites": [],
      "exercise_types": ["dictation", "comprehension_questions", "gap_fill_audio"],
      "priority": "HIGH"
    },
    {
      "lesson_id": "R001",
      "sequence": 5,
      "topic": "review_grammar_writing_week1",
      "skill_focus": "review",
      "secondary_skills": ["grammar", "writing"],
      "cefr_level": "B1",
      "difficulty": 0.55,
      "estimated_minutes": 20,
      "learning_objectives": [
        "Reinforce conditional sentences and passive voice",
        "Apply paragraph structure skills in a short writing task"
      ],
      "prerequisites": ["L001", "L002", "L003"],
      "exercise_types": ["mixed_review", "short_essay", "error_correction"],
      "priority": "REINFORCEMENT"
    }
  ],
  "time_allocation": {
    "weak_areas_percent": 65,
    "maintenance_percent": 15,
    "review_percent": 20
  },
  "adaptation_checkpoints": [
    {"after_lesson": "L004", "action": "mini_reassessment"},
    {"after_lesson": "R001", "action": "plan_revision_if_needed"}
  ]
}
```

### LessonResult (Agent 3 Output)

```json
{
  "result_id": "RES-20260615-L001",
  "learner_id": "LRN-2026-00451",
  "lesson_id": "L001",
  "completed_at": "2026-06-15T10:00:00Z",
  "duration_minutes": 28,
  "exercises_attempted": 15,
  "exercises_correct": 9,
  "accuracy": 0.60,
  "exercise_results": [
    {"exercise_id": "E001", "type": "fill_in_blank", "correct": true, "time_seconds": 25, "difficulty": 0.50},
    {"exercise_id": "E002", "type": "fill_in_blank", "correct": false, "time_seconds": 40, "difficulty": 0.50, "error_type": "tense_confusion", "feedback": "Type 2 conditionals use past simple, not present: 'If I *had* more time...'"},
    {"exercise_id": "E003", "type": "sentence_transformation", "correct": true, "time_seconds": 35, "difficulty": 0.55}
  ],
  "mastery_update": {
    "conditional_sentences": {"before": 0.20, "after": 0.45, "delta": 0.25},
    "grammar_overall": {"before": 0.45, "after": 0.48, "delta": 0.03}
  },
  "adaptation_log": [
    {"exercise": "E006", "action": "difficulty_reduced", "reason": "3 consecutive errors on Type 2 conditionals", "from": 0.60, "to": 0.45},
    {"exercise": "E010", "action": "difficulty_increased", "reason": "4 consecutive correct on Type 1 conditionals", "from": 0.50, "to": 0.65}
  ],
  "spaced_repetition_schedule": {
    "conditional_type_2": {"next_review": "2026-06-16T10:00:00Z", "interval_days": 1},
    "conditional_type_1": {"next_review": "2026-06-18T10:00:00Z", "interval_days": 3}
  },
  "next_lesson_recommendation": "L002"
}
```

---

## 5. Guardrails

### Assessment Integrity
- **Minimum question count** — at least 5 questions per skill dimension for reliable scoring
- **Confidence thresholds** — CEFR level assignments with confidence < 60% are flagged as "tentative" and scheduled for re-assessment
- **No test anxiety amplification** — assessment adapts difficulty to keep learner in the 40–70% accuracy zone (Zone of Proximal Development)
- **Bias mitigation** — question bank must represent diverse cultural contexts; avoid topics that disadvantage specific native-language groups

### Curriculum Safety
- **Prerequisite enforcement** — cannot schedule a lesson whose prerequisites have not been completed or waived
- **Time budget respect** — total planned lesson hours must not exceed the learner's stated weekly budget × plan duration
- **Weakness prioritization** — ≥ 60% of lesson time must target identified weak areas
- **Review cycles** — at least 1 review/reinforcement lesson per 4 new lessons
- **No skill neglect** — even "maintain" skills get at least 10% of lesson time to prevent regression

### Lesson Delivery
- **Frustration detection** — if error rate exceeds 60% for 3+ consecutive exercises, difficulty must be reduced
- **No premature advancement** — mastery < 50% on current topic blocks progression to the next topic
- **Corrective feedback** — every incorrect response must include specific, constructive feedback
- **Spaced repetition** — items answered incorrectly are scheduled for review using SM-2 algorithm intervals
- **Session length limits** — warn learner after 45 minutes; suggest break after 60 minutes continuous study

### Data & Privacy (Simulated)
- **No learner data sharing** — profiles are never shared across learners
- **Right to reset** — learner can request full profile deletion at any time
- **Transparent scoring** — learner can view their full assessment breakdown on request

---

## 6. Success Metrics

| Metric | Target | How Measured |
|--------|--------|-------------|
| **Assessment accuracy** | ≥ 85% agreement with expert-assigned CEFR levels | Compare agent scores vs human assessor on labeled test set |
| **Weakness identification** | ≥ 80% of top-3 weak topics correctly identified | Compare against pre-labeled learner profiles |
| **Plan relevance** | ≥ 90% of lessons target actual weak areas or prerequisites | Audit lesson topics against weakness ranking |
| **Mastery improvement** | ≥ 0.15 score increase per skill after plan completion | Compare pre/post assessment scores |
| **Adaptation responsiveness** | Difficulty adjustment within 3 exercises of sustained error/success | Count exercises between trigger and adaptation |
| **Learner satisfaction** | ≥ 4.0/5.0 on lesson relevance and difficulty fit | Simulated feedback scores |
| **Prerequisite compliance** | 100% of lessons have prerequisites met before delivery | Validate prerequisite chain in plan |
| **Review coverage** | ≥ 1 review lesson per 4 new lessons | Count review-to-new ratio in plans |

---

## 7. File Structure

```
Adaptive_Language_Tutoring/
├── Master.md                                # This file
├── README.md                                # Project overview and run instructions
├── Memory/
│   └── Memory.md                            # CEFR descriptors, adaptation rules, templates
├── Agents/
│   ├── learner_assessment_agent.md          # Agent 1 definition
│   ├── learner_assessment_agent.py          # Agent 1 implementation
│   ├── curriculum_planner_agent.md          # Agent 2 definition
│   ├── curriculum_planner_agent.py          # Agent 2 implementation
│   ├── lesson_delivery_agent.md             # Agent 3 definition
│   └── lesson_delivery_agent.py             # Agent 3 implementation
├── Skills/
│   ├── proficiency_assessment/
│   │   └── proficiency_assessment.md
│   ├── weakness_analysis/
│   │   └── weakness_analysis.md
│   ├── lesson_generation/
│   │   └── lesson_generation.md
│   └── progress_tracking/
│       └── progress_tracking.md
├── Data/
│   ├── sample_learner_profiles.json         # Sample learner registrations
│   ├── question_bank.json                   # Diagnostic test questions by skill & level
│   ├── lesson_templates.json                # Lesson content templates
│   └── cefr_descriptors.json                # CEFR level descriptors and can-do statements
├── main.py                                  # Orchestrator
└── requirements.txt
```
