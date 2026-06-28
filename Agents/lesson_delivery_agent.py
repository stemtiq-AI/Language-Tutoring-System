"""
Agent 3: Lesson Delivery & Adaptation Agent
Delivers lessons, monitors performance, and adapts difficulty in real-time.

Disclaimer: This is an internship project meant for upskilling.
Learner interactions are simulated. Not intended for actual instruction.
"""

import json
import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("LessonDeliveryAgent")

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------

ADAPTATION_CONFIG = {
    "consecutive_errors_threshold": 3,
    "consecutive_correct_threshold": 4,
    "difficulty_step": 0.10,
    "min_difficulty": 0.20,
    "max_difficulty": 0.95,
    "mastery_advancement_threshold": 0.50,
    "learning_rate": 0.30,
    "min_exercises": 8,
    "max_exercises": 25,
    "session_warn_minutes": 45,
    "session_max_minutes": 60,
}

SM2_CONFIG = {
    "default_ease_factor": 2.5,
    "min_ease_factor": 1.3,
    "initial_interval_days": 1,
    "success_threshold": 0.60,
}

# Feedback templates
FEEDBACK_TEMPLATES = {
    "tense_confusion": (
        "This sentence needs the {correct_tense}. Remember: {rule}. "
        "Correct: '{corrected}'"
    ),
    "agreement_error": (
        "The subject '{subject}' requires '{correct_form}'. "
        "Rule: singular subjects take singular verbs."
    ),
    "word_order": (
        "In English, the standard word order is Subject-Verb-Object. "
        "Try: '{corrected}'"
    ),
    "wrong_word": (
        "'{used}' means {actual_meaning}. The word you need is '{correct}', "
        "which means {correct_meaning}."
    ),
    "false_cognate": (
        "Careful! '{word}' looks similar to a word in your language but means "
        "something different in English. The correct word here is '{correct}'."
    ),
    "missing_structure": (
        "Your paragraph needs a {missing_element}. A good paragraph has: "
        "topic sentence → supporting details → conclusion."
    ),
    "cohesion": (
        "Use a linking word here to show {relationship}. "
        "For example: '{connector}'."
    ),
    "generic": (
        "Not quite. The correct answer is '{correct}'. "
        "Review this topic and try again."
    ),
}


# --------------------------------------------------------------------------
# Lesson Delivery & Adaptation Agent
# --------------------------------------------------------------------------

class LessonDeliveryAgent:
    """Delivers lessons with real-time adaptation and spaced repetition."""

    def __init__(self, memory: dict):
        self.memory = memory
        self.config = ADAPTATION_CONFIG
        self.sm2 = SM2_CONFIG

    def run(self, lesson_plan: dict, target_lesson_id: str = None) -> dict:
        """
        Main entry point. Delivers a lesson and returns results.

        Args:
            lesson_plan: LessonPlan dict from Agent 2.
            target_lesson_id: Specific lesson to deliver. If None, delivers the first lesson.

        Returns:
            LessonResult dict.
        """
        learner_id = lesson_plan["learner_id"]
        lessons = lesson_plan["lessons"]

        # Find the target lesson
        if target_lesson_id:
            lesson = next((l for l in lessons if l["lesson_id"] == target_lesson_id), None)
        else:
            lesson = lessons[0] if lessons else None

        if lesson is None:
            logger.error(f"Lesson {target_lesson_id} not found in plan")
            return {"status": "ERROR", "reason": "Lesson not found"}

        logger.info(f"Delivering lesson {lesson['lesson_id']}: {lesson['topic']} to {learner_id}")

        # Step 1: Generate exercises
        exercises = self._generate_exercises(lesson)

        # Step 2: Simulate lesson delivery with adaptation
        exercise_results, adaptation_log = self._deliver_lesson(exercises, lesson["difficulty"])

        # Step 3: Compute accuracy and mastery update
        correct_count = sum(1 for e in exercise_results if e["correct"])
        total_count = len(exercise_results)
        accuracy = correct_count / total_count if total_count > 0 else 0.0

        # Step 4: Update mastery scores
        old_mastery = self._get_current_mastery(lesson["topic"])
        new_mastery = self._update_mastery(old_mastery, accuracy)

        mastery_update = {
            lesson["topic"]: {
                "before": round(old_mastery, 2),
                "after": round(new_mastery, 2),
                "delta": round(new_mastery - old_mastery, 2),
            },
            f"{lesson['skill_focus']}_overall": {
                "before": round(old_mastery, 2),
                "after": round(new_mastery * 0.9, 2),  # Overall moves slower
                "delta": round((new_mastery * 0.9) - old_mastery, 2),
            },
        }

        # Step 5: Compute spaced repetition schedule
        sr_schedule = self._compute_spaced_repetition(lesson["topic"], accuracy)

        # Step 6: Determine next lesson recommendation
        next_lesson = self._recommend_next(lesson, lessons, new_mastery)

        # Step 7: Check session limits
        duration = sum(e["time_seconds"] for e in exercise_results) / 60
        session_warnings = []
        if duration >= self.config["session_warn_minutes"]:
            session_warnings.append("Consider taking a break — you've been studying for 45+ minutes.")
        if duration >= self.config["session_max_minutes"]:
            session_warnings.append("You've been studying for 60+ minutes. Taking breaks improves retention.")

        # Build LessonResult
        result = {
            "result_id": f"RES-{datetime.now(timezone.utc).strftime('%Y%m%d')}-{lesson['lesson_id']}",
            "learner_id": learner_id,
            "lesson_id": lesson["lesson_id"],
            "topic": lesson["topic"],
            "completed_at": datetime.now(timezone.utc).isoformat(),
            "duration_minutes": round(duration, 1),
            "exercises_attempted": total_count,
            "exercises_correct": correct_count,
            "accuracy": round(accuracy, 2),
            "exercise_results": exercise_results,
            "mastery_update": mastery_update,
            "adaptation_log": adaptation_log,
            "spaced_repetition_schedule": sr_schedule,
            "next_lesson_recommendation": next_lesson,
            "session_warnings": session_warnings,
            "advancement_allowed": new_mastery >= self.config["mastery_advancement_threshold"],
        }

        logger.info(
            f"Lesson {lesson['lesson_id']} complete: accuracy {accuracy:.0%}, "
            f"mastery {old_mastery:.2f}→{new_mastery:.2f}, "
            f"advancement {'allowed' if result['advancement_allowed'] else 'blocked'}"
        )
        return result

    # ------------------------------------------------------------------
    # Exercise Generation
    # ------------------------------------------------------------------

    def _generate_exercises(self, lesson: dict) -> list:
        """
        Generate exercises for a lesson based on topic, difficulty, and exercise types.

        In production: this would use an LLM or template engine to generate
        actual language exercises. For demo, we create structured exercise stubs.
        """
        topic = lesson["topic"]
        difficulty = lesson["difficulty"]
        exercise_types = lesson["exercise_types"]
        num_exercises = max(
            self.config["min_exercises"],
            min(self.config["max_exercises"], 15),
        )

        exercises = []
        for i in range(num_exercises):
            ex_type = exercise_types[i % len(exercise_types)]
            ex_difficulty = difficulty + (i - num_exercises // 2) * 0.02  # Slight progression
            ex_difficulty = max(self.config["min_difficulty"], min(self.config["max_difficulty"], ex_difficulty))

            exercise = self._create_exercise(topic, ex_type, ex_difficulty, i + 1)
            exercises.append(exercise)

        return exercises

    def _create_exercise(self, topic: str, ex_type: str, difficulty: float, index: int) -> dict:
        """
        Create a single exercise. In production, this would generate actual content.

        Sample exercises for 'conditional_sentences_type_1_2':
        """
        # Example exercise content by topic (simplified)
        content_samples = {
            "conditional_sentences_type_1_2": {
                "fill_in_blank": {
                    "prompt": f"If I ___ (have) more time, I would learn another language.",
                    "correct_answer": "had",
                    "error_type": "tense_confusion",
                    "feedback_params": {
                        "correct_tense": "past simple",
                        "rule": "Type 2 conditionals use past simple to express unreal/hypothetical situations",
                        "corrected": "If I had more time, I would learn another language.",
                    },
                },
                "sentence_transformation": {
                    "prompt": f"Rewrite using a conditional: 'I don't have a car. I can't drive to work.'",
                    "correct_answer": "If I had a car, I could drive to work.",
                    "error_type": "tense_confusion",
                    "feedback_params": {
                        "correct_tense": "Type 2 conditional",
                        "rule": "Use 'If + past simple, would/could + base verb' for unreal present situations",
                        "corrected": "If I had a car, I could drive to work.",
                    },
                },
                "error_correction": {
                    "prompt": f"Find and correct the error: 'If it will rain tomorrow, we stay home.'",
                    "correct_answer": "If it rains tomorrow, we will stay home.",
                    "error_type": "tense_confusion",
                    "feedback_params": {
                        "correct_tense": "present simple + will",
                        "rule": "Type 1 conditionals use present simple in the if-clause, not 'will'",
                        "corrected": "If it rains tomorrow, we will stay home.",
                    },
                },
            },
        }

        # Get topic-specific content or use generic
        topic_content = content_samples.get(topic, {})
        type_content = topic_content.get(ex_type, {
            "prompt": f"[{ex_type.replace('_', ' ').title()}] Exercise {index} on {topic.replace('_', ' ')}",
            "correct_answer": f"sample_answer_{index}",
            "error_type": "generic",
            "feedback_params": {"correct": f"sample_answer_{index}"},
        })

        return {
            "exercise_id": f"E{index:03d}",
            "type": ex_type,
            "difficulty": round(difficulty, 2),
            "prompt": type_content["prompt"],
            "correct_answer": type_content["correct_answer"],
            "error_type": type_content["error_type"],
            "feedback_params": type_content["feedback_params"],
        }

    # ------------------------------------------------------------------
    # Lesson Delivery with Adaptation
    # ------------------------------------------------------------------

    def _deliver_lesson(self, exercises: list, start_difficulty: float) -> tuple:
        """
        Simulate delivering exercises with real-time adaptation.

        Returns:
            Tuple of (exercise_results, adaptation_log).
        """
        current_difficulty = start_difficulty
        consecutive_correct = 0
        consecutive_incorrect = 0
        adaptation_log = []
        results = []

        for exercise in exercises:
            # Simulate learner response
            # In production: present exercise, wait for response, score it
            response = self._simulate_response(exercise, current_difficulty)

            result = {
                "exercise_id": exercise["exercise_id"],
                "type": exercise["type"],
                "correct": response["correct"],
                "time_seconds": response["time_seconds"],
                "difficulty": round(current_difficulty, 2),
            }

            if not response["correct"]:
                # Generate corrective feedback
                feedback = self._generate_feedback(exercise)
                result["error_type"] = exercise["error_type"]
                result["feedback"] = feedback

                consecutive_incorrect += 1
                consecutive_correct = 0
            else:
                consecutive_correct += 1
                consecutive_incorrect = 0

            results.append(result)

            # Adaptation checks
            if consecutive_incorrect >= self.config["consecutive_errors_threshold"]:
                old_diff = current_difficulty
                current_difficulty = max(
                    self.config["min_difficulty"],
                    current_difficulty - self.config["difficulty_step"],
                )
                adaptation_log.append({
                    "exercise": exercise["exercise_id"],
                    "action": "difficulty_reduced",
                    "reason": f"{consecutive_incorrect} consecutive errors",
                    "from": round(old_diff, 2),
                    "to": round(current_difficulty, 2),
                })
                consecutive_incorrect = 0
                logger.info(f"Adaptation: difficulty reduced {old_diff:.2f} → {current_difficulty:.2f}")

            elif consecutive_correct >= self.config["consecutive_correct_threshold"]:
                old_diff = current_difficulty
                current_difficulty = min(
                    self.config["max_difficulty"],
                    current_difficulty + self.config["difficulty_step"],
                )
                adaptation_log.append({
                    "exercise": exercise["exercise_id"],
                    "action": "difficulty_increased",
                    "reason": f"{consecutive_correct} consecutive correct",
                    "from": round(old_diff, 2),
                    "to": round(current_difficulty, 2),
                })
                consecutive_correct = 0
                logger.info(f"Adaptation: difficulty increased {old_diff:.2f} → {current_difficulty:.2f}")

        return results, adaptation_log

    def _simulate_response(self, exercise: dict, current_difficulty: float) -> dict:
        """
        Simulate a learner's response. In production, this would be real interaction.

        Simulates ~60% accuracy with difficulty-dependent variation.
        """
        base_accuracy = 0.60
        # Higher difficulty → lower chance of correct
        adjusted = base_accuracy - (current_difficulty - 0.50) * 0.4

        # Deterministic simulation using exercise index
        ex_num = int(exercise["exercise_id"].replace("E", ""))
        correct = (ex_num % 5 != 0) and (ex_num % 3 != 0)  # ~60% correct pattern

        return {
            "correct": correct,
            "time_seconds": 20 + (15 if not correct else 5),
            "response": exercise["correct_answer"] if correct else "incorrect_response",
        }

    def _generate_feedback(self, exercise: dict) -> str:
        """Generate specific corrective feedback for an incorrect response."""
        error_type = exercise.get("error_type", "generic")
        params = exercise.get("feedback_params", {})

        template = FEEDBACK_TEMPLATES.get(error_type, FEEDBACK_TEMPLATES["generic"])

        try:
            return template.format(**params)
        except KeyError:
            return FEEDBACK_TEMPLATES["generic"].format(correct=exercise.get("correct_answer", "N/A"))

    # ------------------------------------------------------------------
    # Mastery & Spaced Repetition
    # ------------------------------------------------------------------

    def _get_current_mastery(self, topic: str) -> float:
        """Get current mastery for a topic from memory. Default 0.20 for new topics."""
        # In production: look up from learner's profile in memory
        return 0.20  # Simulated starting mastery

    def _update_mastery(self, old_mastery: float, accuracy: float) -> float:
        """Update mastery score using exponential moving average."""
        lr = self.config["learning_rate"]
        new_mastery = old_mastery + lr * (accuracy - old_mastery)
        return max(0.0, min(1.0, new_mastery))

    def _compute_spaced_repetition(self, topic: str, accuracy: float) -> dict:
        """Compute next review date using SM-2 algorithm."""
        now = datetime.now(timezone.utc)
        ease = self.sm2["default_ease_factor"]

        if accuracy >= self.sm2["success_threshold"]:
            # Successful review — increase interval
            interval_days = self.sm2["initial_interval_days"]
            ease = max(self.sm2["min_ease_factor"], ease + 0.1 * (accuracy - 0.6))
            next_review = now + timedelta(days=interval_days)
        else:
            # Failed — reset to 1 day
            interval_days = 1
            ease = max(self.sm2["min_ease_factor"], ease - 0.20)
            next_review = now + timedelta(days=1)

        return {
            topic: {
                "next_review": next_review.isoformat(),
                "interval_days": interval_days,
                "ease_factor": round(ease, 2),
            }
        }

    # ------------------------------------------------------------------
    # Next Lesson Recommendation
    # ------------------------------------------------------------------

    def _recommend_next(self, current_lesson: dict, all_lessons: list, mastery: float) -> str:
        """Recommend the next lesson based on mastery and plan sequence."""
        if mastery < self.config["mastery_advancement_threshold"]:
            # Not enough mastery — recommend re-practice
            logger.info(f"Mastery {mastery:.2f} < {self.config['mastery_advancement_threshold']} — recommending re-practice")
            return f"{current_lesson['lesson_id']}_retry"

        # Find next lesson in sequence
        current_seq = current_lesson["sequence"]
        next_lessons = [l for l in all_lessons if l["sequence"] == current_seq + 1]

        if next_lessons:
            return next_lessons[0]["lesson_id"]
        else:
            return "PLAN_COMPLETE"


# --------------------------------------------------------------------------
# Standalone execution
# --------------------------------------------------------------------------

if __name__ == "__main__":
    # Simulated LessonPlan with one lesson
    sample_plan = {
        "plan_id": "PLAN-20260615-001",
        "learner_id": "LRN-2026-00451",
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
                "learning_objectives": ["Distinguish Type 1 and Type 2 conditionals"],
                "prerequisites": [],
                "exercise_types": ["fill_in_blank", "sentence_transformation", "error_correction"],
                "priority": "CRITICAL",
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
                "learning_objectives": ["Form passive voice"],
                "prerequisites": [],
                "exercise_types": ["fill_in_blank", "multiple_choice"],
                "priority": "CRITICAL",
            },
        ],
    }

    agent = LessonDeliveryAgent(memory={})
    result = agent.run(sample_plan, target_lesson_id="L001")
    print(json.dumps(result, indent=2, default=str))
