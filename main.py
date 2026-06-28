"""
Orchestrator — Adaptive Language Tutoring System

Runs the 3-agent pipeline:
  1. Learner Assessment Agent — diagnoses proficiency and identifies weak points
  2. Curriculum Planner Agent — generates a personalized lesson plan
  3. Lesson Delivery Agent — delivers lessons with real-time adaptation

Disclaimer: This is an internship project meant for upskilling.
All learner interactions are simulated. Not intended for actual instruction.
"""

import json
import logging
import sys

from Agents.learner_assessment_agent import LearnerAssessmentAgent
from Agents.curriculum_planner_agent import CurriculumPlannerAgent
from Agents.lesson_delivery_agent import LessonDeliveryAgent

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)-25s | %(levelname)-7s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("Orchestrator")


# --------------------------------------------------------------------------
# Orchestrator
# --------------------------------------------------------------------------

def load_json(path: str, fallback=None):
    """Load a JSON file with fallback."""
    try:
        with open(path, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        logger.warning(f"File not found: {path}")
        return fallback if fallback is not None else []


def run_pipeline(learner_registration: dict):
    """
    Execute the full 3-agent tutoring pipeline for a learner.

    Args:
        learner_registration: Dict with learner details (id, native_language, level, goals).
    """
    learner_id = learner_registration["learner_id"]
    learner_name = learner_registration.get("name", learner_id)

    logger.info("=" * 70)
    logger.info("ADAPTIVE LANGUAGE TUTORING PIPELINE — START")
    logger.info(f"Learner: {learner_name} ({learner_id})")
    logger.info("=" * 70)

    # Load shared resources
    question_bank = load_json("Data/question_bank.json", [])
    memory = {"raw": ""}
    try:
        with open("Memory/Memory.md", "r") as f:
            memory["raw"] = f.read()
    except FileNotFoundError:
        pass

    # ── Agent 1: Learner Assessment ──────────────────────────────────────
    logger.info("─" * 70)
    logger.info("STAGE 1: Learner Assessment")
    logger.info("─" * 70)

    assessment_agent = LearnerAssessmentAgent(memory=memory, question_bank=question_bank)
    learner_profile = assessment_agent.run(learner_registration)

    logger.info(f"✓ Assessment complete: overall {learner_profile['overall_cefr_level']}")
    logger.info(f"  Skill scores: {', '.join(f'{k}={v['cefr']}' for k, v in learner_profile['skill_scores'].items())}")
    logger.info(f"  Top weakness: {learner_profile['weakness_ranking'][0]['skill']} ({learner_profile['weakness_ranking'][0]['priority']})")

    # ── Agent 2: Curriculum Planning ─────────────────────────────────────
    logger.info("─" * 70)
    logger.info("STAGE 2: Curriculum Planning")
    logger.info("─" * 70)

    planner_agent = CurriculumPlannerAgent(memory=memory)
    lesson_plan = planner_agent.run(learner_profile)

    logger.info(f"✓ Plan generated: {len(lesson_plan['lessons'])} lessons, {lesson_plan['estimated_total_hours']}h")
    logger.info(f"  Target: {lesson_plan['target_cefr']}, est. {lesson_plan['estimated_weeks']} weeks")
    logger.info(f"  Time allocation: {lesson_plan['time_allocation']}")

    # ── Agent 3: Lesson Delivery (first lesson) ─────────────────────────
    logger.info("─" * 70)
    logger.info("STAGE 3: Lesson Delivery (first lesson)")
    logger.info("─" * 70)

    delivery_agent = LessonDeliveryAgent(memory=memory)
    first_lesson_id = lesson_plan["lessons"][0]["lesson_id"] if lesson_plan["lessons"] else None

    if first_lesson_id:
        lesson_result = delivery_agent.run(lesson_plan, target_lesson_id=first_lesson_id)

        logger.info(f"✓ Lesson {first_lesson_id} delivered")
        logger.info(f"  Accuracy: {lesson_result['accuracy']:.0%}")
        logger.info(f"  Mastery updates: {json.dumps(lesson_result['mastery_update'], indent=4)}")
        logger.info(f"  Adaptations: {len(lesson_result['adaptation_log'])}")
        logger.info(f"  Advancement: {'allowed' if lesson_result['advancement_allowed'] else 'BLOCKED'}")
        logger.info(f"  Next: {lesson_result['next_lesson_recommendation']}")
    else:
        lesson_result = {"status": "NO_LESSONS", "reason": "Plan is empty"}
        logger.warning("No lessons in plan — skipping delivery")

    # ── Summary ──────────────────────────────────────────────────────────
    logger.info("=" * 70)
    logger.info("PIPELINE COMPLETE")
    logger.info("=" * 70)

    summary = {
        "status": "COMPLETED",
        "learner_id": learner_id,
        "learner_name": learner_name,
        "assessment": {
            "overall_cefr": learner_profile["overall_cefr_level"],
            "weakest_skill": learner_profile["weakness_ranking"][0]["skill"],
            "questions_administered": learner_profile["questions_administered"],
        },
        "plan": {
            "plan_id": lesson_plan["plan_id"],
            "target_cefr": lesson_plan["target_cefr"],
            "total_lessons": len(lesson_plan["lessons"]),
            "estimated_hours": lesson_plan["estimated_total_hours"],
        },
        "first_lesson": {
            "lesson_id": first_lesson_id,
            "accuracy": lesson_result.get("accuracy"),
            "advancement_allowed": lesson_result.get("advancement_allowed"),
            "next_recommendation": lesson_result.get("next_lesson_recommendation"),
        },
    }

    logger.info(f"Summary: {json.dumps(summary, indent=2)}")
    return summary


# --------------------------------------------------------------------------
# Entry Point
# --------------------------------------------------------------------------

if __name__ == "__main__":
    # Load sample learner profiles
    learners = load_json("Data/sample_learner_profiles.json", [])

    # Use the first learner by default, or specify index via command line
    learner_index = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    learner = learners[learner_index] if learner_index < len(learners) else learners[0]

    print("\n" + "=" * 70)
    print("  ADAPTIVE LANGUAGE TUTORING SYSTEM")
    print("  Disclaimer: Internship project — all interactions are simulated")
    print("=" * 70 + "\n")

    result = run_pipeline(learner)

    print("\n" + "=" * 70)
    print("  FINAL RESULT")
    print("=" * 70)
    print(json.dumps(result, indent=2))
