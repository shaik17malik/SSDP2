from typing import Any, Dict, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.utils.object_id import to_object_id


DEFAULT_WEIGHTS = {
    "assessment_weight": 0.40,
    "activities_weight": 0.40,
    "modules_weight": 0.20,
    "passing_readiness_threshold": 70.0,
}

SECTION_ORDER = [
    "Quantitative Aptitude",
    "Logical Reasoning",
    "Verbal Ability",
]


async def get_platform_settings(db: AsyncIOMotorDatabase) -> Dict[str, Any]:
    doc = await db.platform_settings.find_one({"_id": "global"})
    if not doc:
        return dict(DEFAULT_WEIGHTS)
    return {
        "assessment_weight": float(doc.get("assessment_weight", 0.40)),
        "activities_weight": float(doc.get("activities_weight", 0.40)),
        "modules_weight": float(doc.get("modules_weight", 0.20)),
        "passing_readiness_threshold": float(doc.get("passing_readiness_threshold", 70.0)),
    }


def compute_overall_readiness(
    assessment_score: float,
    homework_average: float,
    module_progress_pct: float,
    weights: Dict[str, Any],
) -> float:
    w_a = float(weights.get("assessment_weight", 0.40))
    w_h = float(weights.get("activities_weight", 0.40))
    w_m = float(weights.get("modules_weight", 0.20))
    score = (assessment_score * w_a) + (homework_average * w_h) + (module_progress_pct * w_m)
    return round(max(0.0, min(100.0, score)), 2)


async def compute_student_metrics(db: AsyncIOMotorDatabase, user_id: str) -> Dict[str, Any]:
    oid = to_object_id(user_id, "user_id")
    weights = await get_platform_settings(db)

    # Published modules across the 3 sections
    published_modules = await db.modules.find(
        {"is_published": True, "is_archived": {"$ne": True}}
    ).sort("order", 1).to_list(length=300)
    progress_docs = await db.module_progress.find({"user_id": oid}).to_list(length=300)
    prog_by_mod = {str(p["module_id"]): p for p in progress_docs}

    total_modules = len(published_modules)
    completed_modules = sum(
        1 for m in published_modules if prog_by_mod.get(str(m["_id"]), {}).get("is_completed")
    )
    overall_module_progress = (
        round(
            sum(float(prog_by_mod.get(str(m["_id"]), {}).get("completion_percent", 0)) for m in published_modules)
            / total_modules,
            1,
        )
        if total_modules > 0
        else 0.0
    )

    # Practice accuracy (separate from assessments!)
    practice_attempts = await db.practice_attempts.find({"user_id": oid}).sort("created_at", -1).to_list(length=200)
    practice_accuracy = (
        round(
            sum(float(a.get("accuracy_percent", 0)) for a in practice_attempts) / len(practice_attempts),
            1,
        )
        if practice_attempts
        else 0.0
    )

    # Homework metrics (separate from assessments!)
    all_homeworks = await db.homework_assignments.find({"is_active": True}).to_list(length=200)
    hw_subs = await db.homework_submissions.find({"user_id": oid}).to_list(length=200)
    sub_by_hw = {str(s["homework_id"]): s for s in hw_subs}

    pending_homework_count = sum(1 for hw in all_homeworks if str(hw["_id"]) not in sub_by_hw)
    completed_homework_count = sum(
        1 for s in hw_subs if s.get("status") in ("submitted", "evaluated")
    )
    evaluated_hw = [s for s in hw_subs if s.get("status") == "evaluated" and s.get("marks_awarded") is not None]
    homework_average = 0.0
    if evaluated_hw:
        pcts = []
        hw_map = {str(h["_id"]): h for h in all_homeworks}
        for s in evaluated_hw:
            max_m = float(hw_map.get(str(s["homework_id"]), {}).get("max_marks", 20)) or 20.0
            pcts.append(min(100.0, (float(s["marks_awarded"]) / max_m) * 100.0))
        homework_average = round(sum(pcts) / len(pcts), 1)

    # Assessment metrics (independent from practice!)
    assess_attempts = await db.assessment_attempts.find({"user_id": oid}).sort("created_at", -1).to_list(length=200)
    assessment_score = (
        round(
            sum(float(a.get("accuracy_percent", 0)) for a in assess_attempts) / len(assess_attempts),
            1,
        )
        if assess_attempts
        else 0.0
    )

    # Section-wise breakdown
    section_stats: List[Dict[str, Any]] = []
    for sec_name in SECTION_ORDER:
        sec_mods = [m for m in published_modules if m.get("section") == sec_name]
        sec_total = len(sec_mods)
        sec_completed = sum(
            1 for m in sec_mods if prog_by_mod.get(str(m["_id"]), {}).get("is_completed")
        )
        sec_mod_pct = (
            round(
                sum(float(prog_by_mod.get(str(m["_id"]), {}).get("completion_percent", 0)) for m in sec_mods)
                / sec_total,
                1,
            )
            if sec_total > 0
            else 0.0
        )

        sec_assess = [a for a in assess_attempts if a.get("category") == sec_name]
        sec_assess_avg = (
            round(sum(float(a.get("accuracy_percent", 0)) for a in sec_assess) / len(sec_assess), 1)
            if sec_assess
            else 0.0
        )

        sec_mod_ids = {str(m["_id"]) for m in sec_mods}
        sec_practice = [p for p in practice_attempts if str(p.get("module_id")) in sec_mod_ids]
        sec_practice_acc = (
            round(sum(float(p.get("accuracy_percent", 0)) for p in sec_practice) / len(sec_practice), 1)
            if sec_practice
            else 0.0
        )

        section_stats.append(
            {
                "section": sec_name,
                "total_modules": sec_total,
                "completed_modules": sec_completed,
                "learning_progress": sec_mod_pct,
                "practice_accuracy": sec_practice_acc,
                "assessment_score": sec_assess_avg,
                "assessments_taken": len(sec_assess),
            }
        )

    overall_readiness = compute_overall_readiness(
        assessment_score, homework_average, overall_module_progress, weights
    )

    return {
        "overall_readiness": overall_readiness,
        "overall_progress": overall_module_progress,
        "total_modules": total_modules,
        "completed_modules": completed_modules,
        "practice_accuracy": practice_accuracy,
        "practice_attempts_count": len(practice_attempts),
        "homework_total": len(all_homeworks),
        "homework_pending": pending_homework_count,
        "homework_completed": completed_homework_count,
        "homework_average": homework_average,
        "assessment_score": assessment_score,
        "assessments_taken": len(assess_attempts),
        "section_stats": section_stats,
        "weights": weights,
    }
