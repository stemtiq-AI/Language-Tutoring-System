# Adaptive Language Tutoring System

## Overview

A multi-agent AI system that provides **personalized English language tutoring** by diagnosing a learner's weak points across 6 skill dimensions, generating a tailored lesson plan, and delivering adaptive lessons that adjust difficulty in real-time.

The system solves a core problem in language education: traditional courses follow a fixed syllabus that wastes time on topics already mastered and under-serves actual weak points. This system identifies exactly where each learner struggles and builds a curriculum around those gaps.

## Architecture

Three agents work as a pipeline, with a feedback loop for continuous improvement:

```
Learner → [Agent 1: Assessment] → [Agent 2: Curriculum Planner] → [Agent 3: Lesson Delivery] → Updated Profile
              ↑                                                              │
              └──────────────── Feedback Loop (re-assess & re-plan) ─────────┘
```

**Agent 1 — Learner Assessment**: Administers an adaptive diagnostic test using simplified Item Response Theory (IRT). Evaluates 6 skill dimensions (grammar, vocabulary, reading, listening, writing, speaking), maps to CEFR levels (A1–C2), identifies specific weak topics, and detects native language (L1) interference patterns.

**Agent 2 — Curriculum Planner**: Analyzes the weakness profile and generates a sequenced lesson plan. Allocates ≥ 60% of time to weak areas, respects prerequisite dependencies between topics, inserts review lessons at regular intervals, and fits within the learner's stated time budget.

**Agent 3 — Lesson Delivery & Adaptation**: Delivers exercises at calibrated difficulty, monitors responses in real-time, reduces difficulty after 3 consecutive errors, increases after 4 consecutive correct answers, provides specific corrective feedback for every mistake, and schedules spaced repetition reviews using the SM-2 algorithm.

## CEFR Framework

The system uses the Common European Framework of Reference for Languages (CEFR) as its proficiency scale:

| Level | Label | Description |
|-------|-------|-------------|
| A1 | Beginner | Basic phrases, simple interactions |
| A2 | Elementary | Routine tasks, simple communication |
| B1 | Intermediate | Travel situations, describe experiences |
| B2 | Upper Intermediate | Fluent interaction, complex text |
| C1 | Advanced | Flexible, effective language use |
| C2 | Mastery | Near-native comprehension and expression |

## Skill Dimensions Assessed

| Dimension | What's Tested | Example Exercise Types |
|-----------|--------------|----------------------|
| Grammar | Tenses, conditionals, passive voice, agreement | Fill-in-blank, sentence transformation, error correction |
| Vocabulary | Word knowledge, collocations, register | Multiple choice, context clues, matching |
| Reading | Comprehension, inference, speed | Passage questions, summary, true/false |
| Listening | Natural speech, accents, key information | Dictation, gap-fill audio, comprehension |
| Writing | Structure, coherence, register | Guided writing, paragraph ordering |
| Speaking | Fluency, pronunciation, turn-taking | Picture description, role-play prompts |

## Key Algorithms

**Adaptive Testing (IRT)**: Questions get harder when the learner answers correctly and easier when they answer wrong, converging on their true ability level in ~7 questions per skill.

**Mastery Update**: `new_mastery = old + 0.30 × (accuracy - old)` — an exponential moving average that prevents lucky guesses from inflating scores.

**Spaced Repetition (SM-2)**: Failed items are reviewed after 1 day; successful items follow an expanding schedule (1d → 3d → 7d → 18d → 45d) to optimize long-term retention.

**Frustration Guard**: If a learner gets 3+ exercises wrong in a row, difficulty automatically drops by 0.10. If they get 4+ right in a row, it increases by 0.10.

## Project Structure

```
Adaptive_Language_Tutoring/
├── Master.md                              # Full system design and schemas
├── README.md                              # This file
├── Memory/
│   └── Memory.md                          # CEFR descriptors, adaptation rules, session limits
├── Agents/
│   ├── learner_assessment_agent.md/py     # Agent 1: Adaptive diagnostic testing
│   ├── curriculum_planner_agent.md/py     # Agent 2: Personalized lesson sequencing
│   └── lesson_delivery_agent.md/py        # Agent 3: Real-time adaptive delivery
├── Skills/
│   ├── proficiency_assessment/            # CAT algorithm, IRT scoring
│   ├── weakness_analysis/                 # Error pattern detection, L1 interference
│   ├── lesson_generation/                 # Exercise creation, difficulty calibration
│   └── progress_tracking/                 # Mastery model, SM-2 spaced repetition
├── Data/
│   ├── sample_learner_profiles.json       # 3 sample learners (Spanish, Mandarin, Arabic L1)
│   ├── question_bank.json                 # 12 diagnostic questions across skills
│   ├── lesson_templates.json              # Lesson content templates with 3-phase structure
│   └── cefr_descriptors.json              # CEFR level definitions and can-do statements
├── main.py                                # Orchestrator
└── requirements.txt
```

## Running the Demo

The demo uses simulated data and requires only Python 3.8+ (no external dependencies):

```bash
cd Adaptive_Language_Tutoring

# Run with default learner (Maria Garcia, Spanish L1, B1)
python main.py

# Run with second learner (Wei Zhang, Mandarin L1, A2)
python main.py 1

# Run with third learner (Ahmed Hassan, Arabic L1, B2)
python main.py 2
```

## Sample Learner Scenario

**Maria Garcia** (Spanish L1, self-reported B1, goals: business communication + academic writing):

1. **Assessment** finds: grammar=A2, writing=A2, listening=B1, speaking=B1, vocabulary=B1, reading=B2
2. **Planner** generates 12 lessons targeting grammar and writing as CRITICAL priorities, with B2 as the target level
3. **First lesson** on conditional sentences: 60% accuracy, mastery rises from 0.20 to 0.32, difficulty auto-adjusts twice, spaced review scheduled for next day

The system correctly identifies that Maria's reading is already above target (B2) and allocates minimal time there, while focusing heavily on grammar and writing where she's two CEFR levels below target.

## Native Language Interference

The system detects L1-specific error patterns for targeted remediation:

| L1 | Common English Errors |
|----|----------------------|
| Spanish | SV agreement, false cognates, adjective order |
| Mandarin | Article omission, tense confusion, topic-comment structure |
| Arabic | Definiteness errors, copula omission, relative clauses |
| Japanese | Article omission, L/R confusion, preposition errors |
