from typing import Any, Dict, List
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.services.scoring import compute_student_metrics
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_doc


async def generate_recommendations(db: AsyncIOMotorDatabase, user_id: str) -> Dict[str, Any]:
    metrics = await compute_student_metrics(db, user_id)
    oid = to_object_id(user_id, "user_id")

    progress_docs = await db.module_progress.find({"user_id": oid}).to_list(length=200)
    completed_map = {str(p["module_id"]): p for p in progress_docs}

    published_modules = await db.modules.find(
        {"is_published": True, "is_archived": {"$ne": True}}
    ).to_list(length=200)

    competencies = sorted(metrics["competencies"], key=lambda c: c["score"])
    lowest = competencies[:4]
    lowest_names = {c["category"]: c for c in lowest}

    recommended_modules: List[Dict[str, Any]] = []
    # Prioritize uncompleted modules in lowest scoring competencies
    for comp in lowest:
        cat_name = comp["category"]
        for mod in published_modules:
            if mod.get("category") != cat_name:
                continue
            mid = str(mod["_id"])
            prog = completed_map.get(mid, {})
            if prog.get("is_completed"):
                continue
            serialized = serialize_doc(mod)
            reason = (
                f"Prioritized because your {cat_name} competency score is {comp['score']}% "
                f"(Assessment: {comp['assessment_score']}%, Modules: {comp['module_progress']}%)."
                if metrics["assessments_taken"] > 0
                else f"Recommended starter module to build foundational proficiency in {cat_name}."
            )
            serialized["rationale"] = reason
            serialized["priority"] = "High" if comp["score"] < 60 else "Medium"
            serialized["completion_percent"] = prog.get("completion_percent", 0)
            recommended_modules.append(serialized)

    # Also suggest remaining uncompleted modules up to 6 items
    seen_ids = {m["id"] for m in recommended_modules}
    if len(recommended_modules) < 6:
        for mod in published_modules:
            mid = str(mod["_id"])
            if mid in seen_ids or completed_map.get(mid, {}).get("is_completed"):
                continue
            serialized = serialize_doc(mod)
            serialized["rationale"] = f"Next structured step in {mod.get('category')} to round out your readiness score."
            serialized["priority"] = "Normal"
            serialized["completion_percent"] = completed_map.get(mid, {}).get("completion_percent", 0)
            recommended_modules.append(serialized)
            seen_ids.add(mid)
            if len(recommended_modules) >= 6:
                break

    action_items: List[Dict[str, str]] = []
    if metrics["assessments_taken"] == 0:
        action_items.append(
            {
                "type": "assessment",
                "title": "Complete Baseline 20-Question Soft-Skill Diagnostic",
                "rationale": "Taking the diagnostic establishes your competency baseline and unlocks targeted module recommendations.",
                "route": "/student/assessments",
            }
        )
    if metrics["activities_submitted"] == 0:
        action_items.append(
            {
                "type": "activity",
                "title": "Submit Your First Practical Workplace Roleplay",
                "rationale": "Practical activities account for 40% of your Overall Readiness Score.",
                "route": "/student/activities",
            }
        )
    if metrics["interviews_practiced"] == 0:
        action_items.append(
            {
                "type": "interview",
                "title": "Rehearse a STAR Behavioral Interview Prompt",
                "rationale": "Practicing structured STAR responses builds placement confidence and earns +20 XP.",
                "route": "/student/interviews",
            }
        )

    return {
        "overall_readiness": metrics["overall_readiness"],
        "focus_competencies": lowest,
        "recommended_modules": recommended_modules[:6],
        "action_items": action_items,
        "formula_explanation": (
            f"Overall Readiness = (Assessment × {int(metrics['weights']['assessment_weight']*100)}%) "
            f"+ (Activities × {int(metrics['weights']['activities_weight']*100)}%) "
            f"+ (Module Progress × {int(metrics['weights']['modules_weight']*100)}%)"
        ),
        "lowest_categories": list(lowest_names.keys()),
    }
