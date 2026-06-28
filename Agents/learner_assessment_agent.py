"""
Agent 1: Learner Assessment Agent
Administers adaptive diagnostic tests and produces CEFR-aligned learner profiles.

Disclaimer: This is an internship project meant for upskilling.
Assessment is simulated. Not valid for language certification.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("LearnerAssessmentAgent")

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------

SKILL_DIMENSIONS = ["grammar", "vocabulary", "reading", "listening", "writing", "speaking"]

CEFR_SCORE_MAP = {
    "A1": (0.00, 0.17),
    "A2": (0.17, 0.33),
    "B1": (0.33, 0.50),
    "B2": (0.50, 0.67),
    "C1": (0.67, 0.83),
    "C2": (0.83, 1.00),
}

CEFR_MIDPOINTS = {level: (low + high) / 2 for level, (low, high) in CEFR_SCORE_MAP.items()}

CEFR_ORDER = ["A1", "A2", "B1", "B2", "C1", "C2"]

# Native language interference patterns
L1_INTERFERENCE = {
    "Spanish": [
        "Subject-verb agreement errors (Spanish pattern transfer)",
        "False cognates (e.g., 'actually' vs 'actualmente')",
        "Adjective placement (post-nominal Spanish pattern)",
    ],
    "Mandarin": [
        "Article omission (no articles in Mandarin)",
        "Verb tense confusion (Mandarin uses aspect markers, not tenses)",
        "Topic-comment structure interference",
    ],
    "Arabic": [
        "Definiteness errors (Arabic definite article differs)",
        "Verb form after modals",
        "Copula omission in present tense",
    ],
    "Japanese": [
        "Article omission",
        "L/R phoneme confusion",
        "Preposition errors (postposition interference)",
    ],
}

MIN_QUESTIONS_PER_SKILL = 5
CONFIDENCE_THRESHOLD = 0.60
DIFFICULTY_STEP = 0.10


# --------------------------------------------------------------------------
# Learner Assessment Agent
# --------------------------------------------------------------------------

class LearnerAssessmentAgent:
    """Administers adaptive diagnostic tests and produces learner profiles."""

    def __init__(self, memory: dict, question_bank: list):
        """
        Args:
            memory: Shared memory dict.
            question_bank: List of question dicts from question_bank.json.
        """
        self.memory = memory
        self.question_bank = question_bank

    def run(self, learner_registration: dict) -> dict:
        """
        Main entry point. Runs adaptive assessment and returns a LearnerProfile.

        Args:
            learner_registration: Dict with learner_id, native_language, self_reported_level, learning_goals.

        Returns:
            LearnerProfile dict for Agent 2.
        """
        learner_id = learner_registration["learner_id"]
        native_lang = learner_registration.get("native_language", "Unknown")
        self_level = learner_registration.get("self_reported_level", "B1")
        goals = learner_registration.get("learning_goals", [])

        logger.info(f"Starting assessment for {learner_id} (self-reported: {self_level}, L1: {native_lang})")

        # Step 1: Administer adaptive test per skill
        skill_results = {}
        total_questions = 0

        for skill in SKILL_DIMENSIONS:
            result = self._assess_skill(skill, self_level, native_lang)
            skill_results[skill] = result
            total_questions += result["questions_asked"]

        # Step 2: Determine overall CEFR level
        overall_score = sum(r["score"] for r in skill_results.values()) / len(SKILL_DIMENSIONS)
        overall_cefr = self._score_to_cefr(overall_score)

        # Step 3: Rank weaknesses by gap to target
        target_cefr = self._determine_target(self_level, goals)
        target_index = CEFR_ORDER.index(target_cefr)

        weakness_ranking = self._rank_weaknesses(skill_results, target_index)

        # Step 4: Identify specific weak topics
        weak_topics = self._identify_weak_topics(skill_results)

        # Step 5: Identify strengths
        strengths = self._identify_strengths(skill_results)

        # Step 6: Detect L1 interference
        interference = L1_INTERFERENCE.get(native_lang, [f"No specific L1 interference patterns cataloged for {native_lang}"])

        # Build LearnerProfile
        profile = {
            "learner_id": learner_id,
            "assessment_id": f"ASSESS-{datetime.now(timezone.utc).strftime('%Y%m%d')}-001",
            "assessed_at": datetime.now(timezone.utc).isoformat(),
            "overall_cefr_level": overall_cefr,
            "skill_scores": {
                skill: {
                    "cefr": r["cefr"],
                    "score": round(r["score"], 2),
                    "confidence": round(r["confidence"], 2),
                }
                for skill, r in skill_results.items()
            },
            "weakness_ranking": weakness_ranking,
            "identified_weak_topics": weak_topics,
            "strengths": strengths,
            "native_language_interference": interference,
            "questions_administered": total_questions,
            "test_duration_minutes": round(total_questions * 0.5, 1),  # ~30 sec per question
        }

        logger.info(
            f"Assessment complete for {learner_id}: overall {overall_cefr}, "
            f"weakest: {weakness_ranking[0]['skill'] if weakness_ranking else 'N/A'}"
        )
        return profile

    # ------------------------------------------------------------------
    # Adaptive Testing per Skill
    # ------------------------------------------------------------------

    def _assess_skill(self, skill: str, start_level: str, native_lang: str) -> dict:
        """
        Run adaptive test for a single skill dimension.

        Uses simplified IRT: start at self-reported level, adjust difficulty
        based on correctness. Simulates responses for demo.
        """
        start_difficulty = CEFR_MIDPOINTS.get(start_level, 0.42)
        current_difficulty = start_difficulty

        # Simulated question-by-question results
        # In production: actual questions from question_bank, real learner responses
        simulated_results = self._simulate_skill_responses(skill, start_difficulty, native_lang)

        correct_difficulties = []
        all_difficulties = []
        correct_count = 0

        for q in simulated_results:
            all_difficulties.append(current_difficulty)

            if q["correct"]:
                correct_difficulties.append(current_difficulty)
                current_difficulty = min(0.95, current_difficulty + DIFFICULTY_STEP)
                correct_count += 1
            else:
                current_difficulty = max(0.05, current_difficulty - DIFFICULTY_STEP)

        # Estimate ability: average difficulty of correct items
        if correct_difficulties:
            ability_estimate = sum(correct_difficulties) / len(correct_difficulties)
        else:
            ability_estimate = 0.08  # Floor at A1

        # Compute confidence based on consistency and sample size
        n = len(simulated_results)
        accuracy = correct_count / n if n > 0 else 0
        confidence = min(0.95, 0.50 + (n - MIN_QUESTIONS_PER_SKILL) * 0.05 + accuracy * 0.20)

        return {
            "score": ability_estimate,
            "cefr": self._score_to_cefr(ability_estimate),
            "confidence": confidence,
            "questions_asked": n,
            "accuracy": accuracy,
            "results": simulated_results,
        }

    def _simulate_skill_responses(self, skill: str, start_difficulty: float, native_lang: str) -> list:
        """
        Simulate learner responses for a skill. In production, this would
        present actual questions and collect real responses.

        Simulates a learner profile where:
        - grammar and writing are weak (lower accuracy)
        - reading is strong (higher accuracy)
        - other skills are at self-reported level
        """
        # Skill-specific accuracy modifiers (simulating Maria Garcia's profile)
        skill_modifiers = {
            "grammar": -0.15,
            "vocabulary": 0.0,
            "reading": 0.15,
            "listening": -0.05,
            "writing": -0.20,
            "speaking": -0.05,
        }

        base_accuracy = 0.60  # B1-ish baseline
        adjusted_accuracy = base_accuracy + skill_modifiers.get(skill, 0.0)

        num_questions = 7  # 7 questions per skill for demo

        results = []
        for i in range(num_questions):
            # Simple probability model: higher difficulty reduces chance of correct answer
            difficulty = start_difficulty + (i - num_questions // 2) * 0.05
            probability_correct = max(0.10, min(0.90, adjusted_accuracy - (difficulty - 0.40) * 0.5))

            # Deterministic simulation based on threshold
            correct = (i % 3 != 0) if adjusted_accuracy > 0.50 else (i % 3 == 0)

            results.append({
                "question_id": f"Q-{skill[:3].upper()}-{i+1:03d}",
                "skill": skill,
                "difficulty": round(difficulty, 2),
                "correct": correct,
                "time_seconds": 25 + (10 if not correct else 0),
            })

        return results

    # ------------------------------------------------------------------
    # Weakness Analysis
    # ------------------------------------------------------------------

    def _rank_weaknesses(self, skill_results: dict, target_index: int) -> list:
        """Rank skills by gap between current level and target."""
        rankings = []

        for skill, result in skill_results.items():
            current_index = CEFR_ORDER.index(result["cefr"])
            gap = target_index - current_index

            if gap >= 2:
                priority = "CRITICAL"
            elif gap == 1:
                priority = "HIGH"
            elif gap == 0:
                priority = "MODERATE"
            else:
                priority = "MAINTAIN"

            rankings.append({
                "skill": skill,
                "gap_to_target": max(0, gap),
                "priority": priority,
            })

        # Sort: CRITICAL first, then HIGH, then by gap descending
        priority_order = {"CRITICAL": 0, "HIGH": 1, "MODERATE": 2, "MAINTAIN": 3}
        rankings.sort(key=lambda r: (priority_order[r["priority"]], -r["gap_to_target"]))

        return rankings

    def _identify_weak_topics(self, skill_results: dict) -> list:
        """
        Identify specific topics where the learner struggles.

        In production: analyze error patterns from actual responses.
        For demo: return simulated weak topics based on skill scores.
        """
        weak_topics = []

        for skill, result in skill_results.items():
            if result["score"] < 0.50:
                # Add skill-specific weak topics
                topics = self._get_weak_topics_for_skill(skill, result["cefr"])
                weak_topics.extend(topics)

        # Sort by error rate descending
        weak_topics.sort(key=lambda t: t["error_rate"], reverse=True)
        return weak_topics[:5]  # Top 5 weaknesses

    def _get_weak_topics_for_skill(self, skill: str, current_cefr: str) -> list:
        """Return simulated weak topics for a given skill."""
        topic_map = {
            "grammar": [
                {"topic": "conditional_sentences", "skill": "grammar", "error_rate": 0.80},
                {"topic": "passive_voice", "skill": "grammar", "error_rate": 0.75},
                {"topic": "relative_clauses", "skill": "grammar", "error_rate": 0.55},
            ],
            "writing": [
                {"topic": "paragraph_structure", "skill": "writing", "error_rate": 0.70},
                {"topic": "linking_words", "skill": "writing", "error_rate": 0.65},
                {"topic": "formal_register", "skill": "writing", "error_rate": 0.60},
            ],
            "listening": [
                {"topic": "fast_speech_reduction", "skill": "listening", "error_rate": 0.60},
                {"topic": "accent_variation", "skill": "listening", "error_rate": 0.50},
            ],
            "speaking": [
                {"topic": "fluency_hesitation", "skill": "speaking", "error_rate": 0.55},
                {"topic": "pronunciation_stress", "skill": "speaking", "error_rate": 0.50},
            ],
            "vocabulary": [
                {"topic": "academic_vocabulary", "skill": "vocabulary", "error_rate": 0.45},
                {"topic": "collocations", "skill": "vocabulary", "error_rate": 0.40},
            ],
            "reading": [
                {"topic": "inference_skills", "skill": "reading", "error_rate": 0.30},
            ],
        }
        return topic_map.get(skill, [])

    def _identify_strengths(self, skill_results: dict) -> list:
        """Identify topics where the learner performs well."""
        strengths = []
        for skill, result in skill_results.items():
            if result["score"] >= 0.60:
                strengths.append({
                    "topic": f"{skill}_comprehension" if skill == "reading" else f"basic_{skill}",
                    "skill": skill,
                    "accuracy": round(result["accuracy"], 2),
                })
        return strengths

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _score_to_cefr(self, score: float) -> str:
        """Map a numeric score to a CEFR level."""
        for level, (low, high) in CEFR_SCORE_MAP.items():
            if low <= score < high:
                return level
        return "C2" if score >= 0.83 else "A1"

    def _determine_target(self, self_level: str, goals: list) -> str:
        """Determine target CEFR level based on self-reported level and goals."""
        current_index = CEFR_ORDER.index(self_level)

        # Academic/business goals typically require B2+
        if any(g in goals for g in ["academic_writing", "business_communication", "professional"]):
            target_index = max(current_index + 1, CEFR_ORDER.index("B2"))
        else:
            target_index = min(current_index + 1, len(CEFR_ORDER) - 1)

        return CEFR_ORDER[target_index]


# --------------------------------------------------------------------------
# Standalone execution
# --------------------------------------------------------------------------

if __name__ == "__main__":
    agent = LearnerAssessmentAgent(memory={}, question_bank=[])

    registration = {
        "learner_id": "LRN-2026-00451",
        "name": "Maria Garcia",
        "native_language": "Spanish",
        "self_reported_level": "B1",
        "learning_goals": ["business_communication", "academic_writing"],
    }

    profile = agent.run(registration)
    print(json.dumps(profile, indent=2, default=str))
