from fastapi import APIRouter, Depends

from app.core.database import get_db
from app.core.deps import require_roles
from app.core.errors import AppError
from app.services.scoring import compute_student_metrics
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_doc, serialize_list, success_response

router = APIRouter(prefix="/faculty", tags=["Faculty Management"])


async def _get_students_for_actor(db, current_user):
    if current_user["role"] == "admin":
        return await db.users.find({"role": "student"}).sort("full_name", 1).to_list(length=200)
    assignments = await db.faculty_assignments.find(
        {"faculty_id": to_object_id(current_user["id"], "user_id")}
    ).to_list(length=200)
    student_ids = [a["student_id"] for a in assignments]
    if not student_ids:
        return []
    return await db.users.find({"_id": {"$in": student_ids}, "role": "student"}).to_list(length=200)


@router.get("/dashboard")
async def faculty_dashboard(current_user=Depends(require_roles("faculty", "admin"))):
    db = get_db()
    students = await _get_students_for_actor(db, current_user)
    pending_hw = await db.homework_submissions.count_documents({"status": "submitted"})
    evaluated_hw = await db.homework_submissions.count_documents({"status": "evaluated"})
    published_modules = await db.modules.count_documents({"is_published": True, "is_archived": {"$ne": True}})
    question_bank_total = await db.question_bank.count_documents({"is_active": True})

    readiness_values = []
    for st in students:
        m = await compute_student_metrics(db, str(st["_id"]))
        readiness_values.append(m["overall_readiness"])
    avg_readiness = round(sum(readiness_values) / len(readiness_values), 1) if readiness_values else 0.0

    return success_response(
        {
            "assigned_students_count": len(students),
            "pending_reviews_count": pending_hw,
            "reviewed_count": evaluated_hw,
            "published_modules_count": published_modules,
            "question_bank_total": question_bank_total,
            "average_cohort_readiness": avg_readiness,
        }
    )


@router.get("/students")
async def list_assigned_students(current_user=Depends(require_roles("faculty", "admin"))):
    db = get_db()
    students = await _get_students_for_actor(db, current_user)
    items = []
    for st in students:
        doc = serialize_doc(st, exclude=["password_hash"])
        metrics = await compute_student_metrics(db, doc["id"])
        doc["overall_readiness"] = metrics["overall_readiness"]
        doc["assessment_score"] = metrics["assessment_score"]
        doc["module_progress"] = metrics["overall_progress"]
        doc["practice_accuracy"] = metrics["practice_accuracy"]
        items.append(doc)
    return success_response({"students": items})


@router.get("/students/{student_id}")
async def get_student_record(
    student_id: str,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    st_oid = to_object_id(student_id, "student_id")
    student = await db.users.find_one({"_id": st_oid, "role": "student"})
    if not student:
        raise AppError("STUDENT_NOT_FOUND", "Student not found.", status_code=404)

    metrics = await compute_student_metrics(db, student_id)
    hw_subs = await db.homework_submissions.find({"user_id": st_oid}).sort("submitted_at", -1).to_list(length=50)
    attempts = await db.assessment_attempts.find({"user_id": st_oid}).sort("created_at", -1).to_list(length=20)

    return success_response(
        {
            "student": serialize_doc(student, exclude=["password_hash"]),
            "metrics": metrics,
            "homework_submissions": serialize_list(hw_subs),
            "assessments": serialize_list(attempts, exclude=["question_results", "answers"]),
        }
    )


@router.get("/reports")
async def faculty_reports(current_user=Depends(require_roles("faculty", "admin"))):
    db = get_db()
    students = await _get_students_for_actor(db, current_user)
    buckets = {"0-49": 0, "50-69": 0, "70-84": 0, "85-100": 0}
    cohort = []
    for st in students:
        m = await compute_student_metrics(db, str(st["_id"]))
        score = m["overall_readiness"]
        if score < 50:
            buckets["0-49"] += 1
        elif score < 70:
            buckets["50-69"] += 1
        elif score < 85:
            buckets["70-84"] += 1
        else:
            buckets["85-100"] += 1
        cohort.append(
            {
                "id": str(st["_id"]),
                "full_name": st["full_name"],
                "usn": st.get("usn", "—"),
                "overall_readiness": score,
                "assessment_score": m["assessment_score"],
                "module_progress": m["overall_progress"],
                "practice_accuracy": m["practice_accuracy"],
            }
        )

    distribution = [{"band": k, "count": v} for k, v in buckets.items()]
    return success_response({"distribution": distribution, "cohort": cohort})
