from datetime import datetime, timedelta, timezone
import csv
from io import StringIO
from fastapi import APIRouter, Depends
from fastapi.responses import Response

from app.core.database import get_db
from app.core.deps import require_roles
from app.core.errors import AppError
from app.services.pdf import generate_student_pdf_report
from app.services.scoring import compute_student_metrics
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_list, success_response

router = APIRouter(prefix="/progress", tags=["Progress & PDF Reports"])


async def _build_weekly_engagement(db, user_oid):
    now = datetime.now(timezone.utc)
    days = []
    ledger = await db.points_ledger.find({"user_id": user_oid}).to_list(length=200)
    for offset in range(6, -1, -1):
        day = (now - timedelta(days=offset)).date()
        pts = 0
        actions = 0
        for item in ledger:
            created = item.get("created_at")
            if created:
                if created.tzinfo is None:
                    created = created.replace(tzinfo=timezone.utc)
                if created.date() == day:
                    pts += int(item.get("points", 0))
                    actions += 1
        days.append({"day": day.strftime("%a"), "date": day.isoformat(), "points": pts, "actions": actions})
    return days


async def _build_pdf_bytes(db, student_id: str) -> tuple[bytes, str]:
    oid = to_object_id(student_id, "student_id")
    student = await db.users.find_one({"_id": oid, "role": "student"})
    if not student:
        raise AppError("STUDENT_NOT_FOUND", "Student account not found.", status_code=404)

    metrics = await compute_student_metrics(db, student_id)
    recent_assessments = (
        await db.assessment_attempts.find({"user_id": oid}).sort("created_at", -1).to_list(length=10)
    )
    hw_records = (
        await db.homework_submissions.find({"user_id": oid}).sort("submitted_at", -1).to_list(length=10)
    )
    pdf_bytes = generate_student_pdf_report(student, metrics, recent_assessments, hw_records)
    usn = student.get("usn", "student")
    return pdf_bytes, f"SSDP_Progress_Report_{usn}.pdf"


@router.get("/me")
async def my_progress(current_user=Depends(require_roles("student"))):
    db = get_db()
    user_oid = to_object_id(current_user["id"], "user_id")
    metrics = await compute_student_metrics(db, current_user["id"])
    weekly = await _build_weekly_engagement(db, user_oid)

    recent_assessments = (
        await db.assessment_attempts.find({"user_id": user_oid}).sort("created_at", -1).to_list(length=15)
    )
    recent_practice = (
        await db.practice_attempts.find({"user_id": user_oid}).sort("created_at", -1).to_list(length=10)
    )
    hw_subs = await db.homework_submissions.find({"user_id": user_oid}).sort("submitted_at", -1).to_list(length=20)
    sub_hw_ids = {str(s["homework_id"]) for s in hw_subs}
    all_hw = await db.homework_assignments.find({"is_active": True}).sort("due_date", 1).to_list(length=50)
    pending_homework = [h for h in all_hw if str(h["_id"]) not in sub_hw_ids]

    upcoming_assessments = await db.assessments.find({"is_active": True}).sort("order", 1).to_list(length=10)
    recent_ledger = await db.points_ledger.find({"user_id": user_oid}).sort("created_at", -1).to_list(length=8)

    # Personalized recommendations strictly from actual assessment results
    weak_topics = []
    strong_topics = []
    for att in recent_assessments[:5]:
        for t in att.get("weak_areas", []):
            if t not in weak_topics:
                weak_topics.append(t)
        for t in att.get("strong_areas", []):
            if t not in strong_topics:
                strong_topics.append(t)

    if recent_assessments:
        if weak_topics:
            recommendation_text = (
                f"Based on your assessment results, your strong topics include "
                f"{', '.join(strong_topics[:2]) if strong_topics else 'core fundamentals'}, "
                f"and you need more practice in {', '.join(weak_topics[:3])}."
            )
        else:
            recommendation_text = "Great work across your completed assessments! Keep revising advanced modules to maintain top accuracy."
    else:
        recommendation_text = "Complete your first Weekly Assessment to unlock personalized topic recommendations."

    return success_response(
        {
            "metrics": metrics,
            "weekly_engagement": weekly,
            "assessment_history": serialize_list(recent_assessments, exclude=["question_results", "answers"]),
            "practice_history": serialize_list(recent_practice, exclude=["answers"]),
            "homework_submissions": serialize_list(hw_subs),
            "pending_homework": serialize_list(pending_homework),
            "upcoming_assessments": serialize_list(upcoming_assessments),
            "recent_activity": serialize_list(recent_ledger),
            "weak_topics": weak_topics,
            "strong_topics": strong_topics,
            "recommendation_text": recommendation_text,
        }
    )


@router.get("/history")
async def learning_history(current_user=Depends(require_roles("student"))):
    db = get_db()
    user_oid = to_object_id(current_user["id"], "user_id")
    assessments = await db.assessment_attempts.find({"user_id": user_oid}).sort("created_at", -1).to_list(length=50)
    practice = await db.practice_attempts.find({"user_id": user_oid}).sort("created_at", -1).to_list(length=50)
    homework = await db.homework_submissions.find({"user_id": user_oid}).sort("submitted_at", -1).to_list(length=50)
    ledger = await db.points_ledger.find({"user_id": user_oid}).sort("created_at", -1).to_list(length=50)

    return success_response(
        {
            "assessments": serialize_list(assessments, exclude=["question_results", "answers"]),
            "practice": serialize_list(practice, exclude=["answers"]),
            "homework": serialize_list(homework),
            "activity_log": serialize_list(ledger),
        }
    )


@router.get("/leaderboard")
async def get_leaderboard():
    db = get_db()
    students = await db.users.find({"role": "student", "is_active": True}).sort("points", -1).to_list(length=50)
    entries = []
    for idx, st in enumerate(students, start=1):
        name_parts = st.get("full_name", "Student").split()
        masked = f"{name_parts[0]} {name_parts[-1][0]}." if len(name_parts) > 1 else name_parts[0]
        entries.append(
            {
                "rank": idx,
                "display_name": masked,
                "branch": st.get("branch", "—"),
                "semester": st.get("semester", "—"),
                "points": int(st.get("points", 0)),
                "streak_days": int(st.get("streak_days", 1)),
            }
        )
    return success_response({"leaderboard": entries})


@router.get("/report.pdf")
async def download_my_pdf(current_user=Depends(require_roles("student"))):
    db = get_db()
    pdf_bytes, filename = await _build_pdf_bytes(db, current_user["id"])
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/export.csv")
async def export_my_csv(current_user=Depends(require_roles("student"))):
    db = get_db()
    user_oid = to_object_id(current_user["id"], "user_id")
    metrics = await compute_student_metrics(db, current_user["id"])
    assessments = await db.assessment_attempts.find({"user_id": user_oid}).sort("created_at", -1).to_list(length=50)

    buf = StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Record Type", "Section / Topic", "Score / Progress", "Details", "Date"])
    writer.writerow(["Student Profile", current_user.get("full_name", ""), current_user.get("usn", ""), current_user.get("email", ""), datetime.now(timezone.utc).strftime("%Y-%m-%d")])
    for s in metrics.get("section_stats", []):
        writer.writerow([
            "Section Summary",
            s["section"],
            f"Learning {s['learning_progress']}% | Assessment {s['assessment_score']}%",
            f"Completed {s['completed_modules']}/{s['total_modules']} modules | Practice {s['practice_accuracy']}%",
            datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        ])
    for a in assessments:
        created = a.get("created_at")
        date_str = created.strftime("%Y-%m-%d") if hasattr(created, "strftime") else str(created or "")
        writer.writerow([
            "Assessment Attempt",
            a.get("assessment_title", ""),
            f"{a.get('accuracy_percent', 0)}%",
            f"{a.get('marks_obtained', 0)}/{a.get('total_marks', 0)} marks",
            date_str,
        ])

    usn = current_user.get("usn", "student")
    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="SSDP_Learning_Data_{usn}.csv"'},
    )


@router.get("/reports/{student_id}/pdf")
async def download_student_pdf(
    student_id: str,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    pdf_bytes, filename = await _build_pdf_bytes(db, student_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
