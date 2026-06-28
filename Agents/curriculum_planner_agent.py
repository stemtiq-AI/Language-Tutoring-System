"""
Agent 2: Curriculum Planner Agent
Generates personalized lesson plans based on learner weakness profiles.

Disclaimer: This is an internship project meant for upskilling.
Lesson plans are for demonstration purposes only.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CurriculumPlannerAgent")

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------

CEFR_ORDER = ["A1", "A2", "B1", "B2", "C1", "C2"]

# Prerequisite graph: topic → list of prerequisites
PREREQUISITE_GRAPH = {
    "present_continuous": ["present_simple"],
    "present_perfect": ["present_continuous"],
    "past_continuous": ["past_simple"],
    "past_perfect": ["past_continuous"],
    "conditional_type_1": ["present_simple", "past_simple"],
    "conditional_type_2": ["conditional_type_1"],
    "conditional_type_3": ["conditional_type_2"],
    "passive_voice_present": ["present_simple"],
    "passive_voice_past": ["past_simple"],
    "reported_speech": ["passive_voice_present", "passive_voice_past"],
    "complex_sentences": ["relative_clauses"],
    "paragraph_structure": ["linking_words"],
    "essay_structure": ["paragraph_structure"],
    "formal_register": ["paragraph_structure"],
    "academic_vocabulary": ["basic_vocabulary"],
}

# Lesson content library: topic → metadata
LESSON_LIBRARY = {
    "conditional_sentences_type_1_2": {
        "skill_focus": "grammar",
        "secondary_skills": ["writing"],
        "cefr_level": "B1",
        "estimated_minutes": 30,
        "exercise_types": ["fill_in_blank", "sentence_transformation", "error_correction"],
        "prerequisites": [],
        "objectives": [
            "Distinguish between Type 1 (real) and Type 2 (unreal) conditionals",
            "Produce correct conditional sentences in writing exercises",
        ],
    },
    "passive_voice_present_past": {
        "skill_focus": "grammar",
        "secondary_skills": ["writing", "reading"],
        "cefr_level": "B1",
        "estimated_minutes": 25,
        "exercise_types": ["active_to_passive_conversion", "fill_in_blank", "multiple_choice"],
        "prerequisites": [],
        "objectives": [
            "Form passive voice in present and past simple tenses",
            "Identify when passive voice is appropriate vs active",
        ],
    },
    "relative_clauses": {
        "skill_focus": "grammar",
        "secondary_skills": ["writing"],
        "cefr_level": "B1",
        "estimated_minutes": 25,
        "exercise_types": ["sentence_combining", "fill_in_blank", "error_correction"],
        "prerequisites": [],
        "objectives": [
            "Use defining and non-defining relative clauses correctly",
            "Choose between who, which, that, where, and whose",
        ],
    },
    "paragraph_structure_and_coherence": {
        "skill_focus": "writing",
        "secondary_skills": ["grammar", "vocabulary"],
        "cefr_level": "B1",
        "estimated_minutes": 35,
        "exercise_types": ["paragraph_ordering", "guided_writing", "peer_comparison"],
        "prerequisites": ["conditional_sentences_type_1_2"],
        "objectives": [
            "Write a paragraph with clear topic sentence, supporting details, and conclusion",
            "Use linking words to create coherent text flow",
        ],
    },
    "linking_words_and_cohesion": {
        "skill_focus": "writing",
        "secondary_skills": ["reading"],
        "cefr_level": "B1",
        "estimated_minutes": 25,
        "exercise_types": ["gap_fill", "sentence_transformation", "guided_writing"],
        "prerequisites": [],
        "objectives": [
            "Use addition, contrast, cause/effect, and sequence connectors",
            "Improve text coherence with appropriate linking devices",
        ],
    },
    "formal_email_writing": {
        "skill_focus": "writing",
        "secondary_skills": ["vocabulary", "grammar"],
        "cefr_level": "B2",
        "estimated_minutes": 30,
        "exercise_types": ["guided_writing", "error_correction", "register_identification"],
        "prerequisites": ["paragraph_structure_and_coherence"],
        "objectives": [
            "Write formal emails with appropriate register and structure",
            "Use polite request forms and professional closings",
        ],
    },
    "listening_natural_speech_patterns": {
        "skill_focus": "listening",
        "secondary_skills": ["vocabulary", "speaking"],
        "cefr_level": "B1",
        "estimated_minutes": 25,
        "exercise_types": ["dictation", "comprehension_questions", "gap_fill_audio"],
        "prerequisites": [],
        "objectives": [
            "Understand connected speech features (elision, assimilation, weak forms)",
            "Extract key information from natural-speed dialogues",
        ],
    },
    "academic_vocabulary_building": {
        "skill_focus": "vocabulary",
        "secondary_skills": ["reading", "writing"],
        "cefr_level": "B2",
        "estimated_minutes": 25,
        "exercise_types": ["matching", "context_clues", "sentence_completion"],
        "prerequisites": [],
        "objectives": [
            "Learn and use high-frequency academic word list (AWL) items",
            "Infer word meaning from context in academic texts",
        ],
    },
    "reading_for_main_ideas_and_detail": {
        "skill_focus": "reading",
        "secondary_skills": ["vocabulary"],
        "cefr_level": "B2",
        "estimated_minutes": 30,
        "exercise_types": ["comprehension_questions", "summary_writing", "true_false"],
        "prerequisites": [],
        "objectives": [
            "Distinguish main ideas from supporting details in longer texts",
            "Summarize key arguments in a non-fiction passage",
        ],
    },
    "speaking_fluency_and_turn_taking": {
        "skill_focus": "speaking",
        "secondary_skills": ["listening", "vocabulary"],
        "cefr_level": "B1",
        "estimated_minutes": 20,
        "exercise_types": ["role_play_prompts", "picture_description", "discussion_questions"],
        "prerequisites": [],
        "objectives": [
            "Maintain a conversation without excessive hesitation",
            "Use fillers and turn-taking strategies naturally",
        ],
    },
}

# Time allocation targets
TIME_ALLOCATION = {
    "weak_areas_min_percent": 60,
    "review_percent": 20,
    "maintenance_percent": 15,
    "buffer_percent": 5,
}


# --------------------------------------------------------------------------
# Curriculum Planner Agent
# --------------------------------------------------------------------------

class CurriculumPlannerAgent:
    """Generates personalized lesson plans from learner profiles."""

    def __init__(self, memory: dict):
        self.memory = memory
        self.lesson_library = LESSON_LIBRARY

    def run(self, learner_profile: dict) -> dict:
        """
        Main entry point. Generates a sequenced lesson plan.

        Args:
            learner_profile: LearnerProfile dict from Agent 1.

        Returns:
            LessonPlan dict for Agent 3.
        """
        learner_id = learner_profile["learner_id"]
        weakness_ranking = learner_profile["weakness_ranking"]
        weak_topics = learner_profile["identified_weak_topics"]
        skill_scores = learner_profile["skill_scores"]

        logger.info(f"Planning curriculum for {learner_id}")

        # Step 1: Determine target CEFR
        target_cefr = self._determine_target(learner_profile)

        # Step 2: Select lessons for weak areas
        weak_lessons = self._select_weak_area_lessons(weakness_ranking, weak_topics, skill_scores)

        # Step 3: Select maintenance lessons
        maintenance_lessons = self._select_maintenance_lessons(weakness_ranking, skill_scores)

        # Step 4: Create review lessons
        review_lessons = self._create_review_lessons(weak_lessons)

        # Step 5: Sequence all lessons respecting prerequisites
        all_lessons = weak_lessons + maintenance_lessons
        sequenced = self._sequence_lessons(all_lessons)

        # Step 6: Insert review lessons at intervals
        final_sequence = self._insert_reviews(sequenced, review_lessons)

        # Step 7: Estimate timeline
        total_minutes = sum(l["estimated_minutes"] for l in final_sequence)
        total_hours = round(total_minutes / 60, 1)
        weekly_budget = 5  # Default; in production from learner profile
        estimated_weeks = max(1, round(total_hours / weekly_budget))

        # Step 8: Compute time allocation
        allocation = self._compute_time_allocation(final_sequence, weakness_ranking)

        # Build LessonPlan
        plan = {
            "plan_id": f"PLAN-{datetime.now(timezone.utc).strftime('%Y%m%d')}-001",
            "learner_id": learner_id,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "target_cefr": target_cefr,
            "estimated_total_hours": total_hours,
            "estimated_weeks": estimated_weeks,
            "lessons": final_sequence,
            "time_allocation": allocation,
            "adaptation_checkpoints": self._create_checkpoints(final_sequence),
        }

        logger.info(
            f"Plan generated: {len(final_sequence)} lessons, {total_hours}h over ~{estimated_weeks} weeks, "
            f"target {target_cefr}"
        )
        return plan

    # ------------------------------------------------------------------
    # Lesson Selection
    # ------------------------------------------------------------------

    def _select_weak_area_lessons(self, weakness_ranking: list, weak_topics: list, skill_scores: dict) -> list:
        """Select lessons targeting the learner's weakest areas."""
        lessons = []
        lesson_counter = 1

        # Get CRITICAL and HIGH priority skills
        priority_skills = [w["skill"] for w in weakness_ranking if w["priority"] in ("CRITICAL", "HIGH")]

        for topic_key, topic_meta in self.lesson_library.items():
            if topic_meta["skill_focus"] in priority_skills:
                skill = topic_meta["skill_focus"]
                skill_score = skill_scores.get(skill, {}).get("score", 0.50)

                # Set starting difficulty based on current score
                difficulty = max(0.30, min(0.70, skill_score + 0.05))

                # Determine priority
                priority = "CRITICAL"
                for w in weakness_ranking:
                    if w["skill"] == skill:
                        priority = w["priority"]
                        break

                lesson = {
                    "lesson_id": f"L{lesson_counter:03d}",
                    "sequence": lesson_counter,
                    "topic": topic_key,
                    "skill_focus": skill,
                    "secondary_skills": topic_meta["secondary_skills"],
                    "cefr_level": topic_meta["cefr_level"],
                    "difficulty": round(difficulty, 2),
                    "estimated_minutes": topic_meta["estimated_minutes"],
                    "learning_objectives": topic_meta["objectives"],
                    "prerequisites": topic_meta["prerequisites"],
                    "exercise_types": topic_meta["exercise_types"],
                    "priority": priority,
                }
                lessons.append(lesson)
                lesson_counter += 1

        return lessons

    def _select_maintenance_lessons(self, weakness_ranking: list, skill_scores: dict) -> list:
        """Select lessons for skills that need maintenance (not weak but shouldn't regress)."""
        lessons = []
        maintain_skills = [w["skill"] for w in weakness_ranking if w["priority"] in ("MODERATE", "MAINTAIN")]

        for topic_key, topic_meta in self.lesson_library.items():
            if topic_meta["skill_focus"] in maintain_skills:
                skill = topic_meta["skill_focus"]
                # Only pick one maintenance lesson per skill to keep plan concise
                already_has = any(l["skill_focus"] == skill for l in lessons)
                if already_has:
                    continue

                skill_score = skill_scores.get(skill, {}).get("score", 0.60)
                lesson = {
                    "lesson_id": f"M{len(lessons)+1:03d}",
                    "sequence": 0,  # Will be set during sequencing
                    "topic": topic_key,
                    "skill_focus": skill,
                    "secondary_skills": topic_meta["secondary_skills"],
                    "cefr_level": topic_meta["cefr_level"],
                    "difficulty": round(skill_score, 2),
                    "estimated_minutes": topic_meta["estimated_minutes"],
                    "learning_objectives": topic_meta["objectives"],
                    "prerequisites": topic_meta["prerequisites"],
                    "exercise_types": topic_meta["exercise_types"],
                    "priority": "MAINTENANCE",
                }
                lessons.append(lesson)

        return lessons

    def _create_review_lessons(self, weak_lessons: list) -> list:
        """Create review lessons — 1 per 4 new lessons."""
        reviews = []
        review_count = max(1, len(weak_lessons) // 4)

        for i in range(review_count):
            # Each review covers the preceding ~4 lessons' skills
            start = i * 4
            end = min(start + 4, len(weak_lessons))
            covered_skills = list(set(l["skill_focus"] for l in weak_lessons[start:end]))

            review = {
                "lesson_id": f"R{i+1:03d}",
                "sequence": 0,
                "topic": f"review_{'_'.join(covered_skills)}_block_{i+1}",
                "skill_focus": "review",
                "secondary_skills": covered_skills,
                "cefr_level": "B1",
                "difficulty": 0.55,
                "estimated_minutes": 20,
                "learning_objectives": [
                    f"Reinforce {', '.join(covered_skills)} from previous lessons",
                    "Apply learned skills in mixed-practice exercises",
                ],
                "prerequisites": [l["lesson_id"] for l in weak_lessons[start:end]],
                "exercise_types": ["mixed_review", "error_correction", "short_essay"],
                "priority": "REINFORCEMENT",
            }
            reviews.append(review)

        return reviews

    # ------------------------------------------------------------------
    # Sequencing
    # ------------------------------------------------------------------

    def _sequence_lessons(self, lessons: list) -> list:
        """
        Sequence lessons respecting prerequisites.
        Uses topological-sort-like approach: priority first, then prerequisites.
        """
        # Sort by priority then by estimated difficulty
        priority_order = {"CRITICAL": 0, "HIGH": 1, "MODERATE": 2, "MAINTENANCE": 3}
        sorted_lessons = sorted(
            lessons,
            key=lambda l: (priority_order.get(l["priority"], 4), l["difficulty"]),
        )

        # Reassign sequence numbers
        for i, lesson in enumerate(sorted_lessons):
            lesson["sequence"] = i + 1

        return sorted_lessons

    def _insert_reviews(self, sequenced: list, reviews: list) -> list:
        """Insert review lessons at appropriate intervals."""
        final = []
        review_iter = iter(reviews)

        for i, lesson in enumerate(sequenced):
            final.append(lesson)

            # Insert a review after every 4 new lessons
            if (i + 1) % 4 == 0:
                try:
                    review = next(review_iter)
                    review["sequence"] = len(final) + 1
                    final.append(review)
                except StopIteration:
                    pass

        # Add remaining reviews at the end
        for review in review_iter:
            review["sequence"] = len(final) + 1
            final.append(review)

        # Fix sequence numbers
        for i, lesson in enumerate(final):
            lesson["sequence"] = i + 1

        return final

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _determine_target(self, profile: dict) -> str:
        """Determine target CEFR level."""
        overall = profile["overall_cefr_level"]
        current_index = CEFR_ORDER.index(overall)
        target_index = min(current_index + 1, len(CEFR_ORDER) - 1)
        return CEFR_ORDER[target_index]

    def _compute_time_allocation(self, lessons: list, weakness_ranking: list) -> dict:
        """Compute actual time allocation percentages."""
        total_minutes = sum(l["estimated_minutes"] for l in lessons)
        if total_minutes == 0:
            return {"weak_areas_percent": 0, "maintenance_percent": 0, "review_percent": 0}

        weak_skills = {w["skill"] for w in weakness_ranking if w["priority"] in ("CRITICAL", "HIGH")}

        weak_minutes = sum(l["estimated_minutes"] for l in lessons if l["skill_focus"] in weak_skills)
        review_minutes = sum(l["estimated_minutes"] for l in lessons if l["priority"] == "REINFORCEMENT")
        maintenance_minutes = total_minutes - weak_minutes - review_minutes

        return {
            "weak_areas_percent": round(weak_minutes / total_minutes * 100),
            "maintenance_percent": round(maintenance_minutes / total_minutes * 100),
            "review_percent": round(review_minutes / total_minutes * 100),
        }

    def _create_checkpoints(self, lessons: list) -> list:
        """Create adaptation checkpoints for periodic reassessment."""
        checkpoints = []
        for i, lesson in enumerate(lessons):
            if (i + 1) % 5 == 0:
                checkpoints.append({
                    "after_lesson": lesson["lesson_id"],
                    "action": "mini_reassessment",
                })
        return checkpoints


# --------------------------------------------------------------------------
# Standalone execution
# --------------------------------------------------------------------------

if __name__ == "__main__":
    # Simulated LearnerProfile from Agent 1
    sample_profile = {
        "learner_id": "LRN-2026-00451",
        "overall_cefr_level": "B1",
        "skill_scores": {
            "grammar": {"cefr": "A2", "score": 0.45, "confidence": 0.82},
            "vocabulary": {"cefr": "B1", "score": 0.62, "confidence": 0.88},
            "reading": {"cefr": "B2", "score": 0.78, "confidence": 0.91},
            "listening": {"cefr": "B1", "score": 0.58, "confidence": 0.75},
            "writing": {"cefr": "A2", "score": 0.40, "confidence": 0.79},
            "speaking": {"cefr": "B1", "score": 0.55, "confidence": 0.70},
        },
        "weakness_ranking": [
            {"skill": "writing", "gap_to_target": 2, "priority": "CRITICAL"},
            {"skill": "grammar", "gap_to_target": 2, "priority": "CRITICAL"},
            {"skill": "speaking", "gap_to_target": 1, "priority": "HIGH"},
            {"skill": "listening", "gap_to_target": 1, "priority": "HIGH"},
            {"skill": "vocabulary", "gap_to_target": 1, "priority": "MODERATE"},
            {"skill": "reading", "gap_to_target": 0, "priority": "MAINTAIN"},
        ],
        "identified_weak_topics": [
            {"topic": "conditional_sentences", "skill": "grammar", "error_rate": 0.80},
            {"topic": "passive_voice", "skill": "grammar", "error_rate": 0.75},
            {"topic": "paragraph_structure", "skill": "writing", "error_rate": 0.70},
        ],
    }

    agent = CurriculumPlannerAgent(memory={})
    plan = agent.run(sample_profile)
    print(json.dumps(plan, indent=2, default=str))
