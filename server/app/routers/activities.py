from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Optional
import uuid
from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import require_roles
from app.core.errors import AppError
from app.schemas.activities import ActivityReviewRequest
from app.services.gamification import award_points
from app.services.notifications import create_notification
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_doc, success_response

router = APIRouter(prefix="/activities", tags=["Practical Activities"])

ALLOWED_TRANSITIONS = {
    None: {"draft", "submitted"},
    "draft": {"draft", "submitted"},
    "revision_required": {"draft", "submitted"},
    "submitted": {"under_review", "reviewed", "revision_required"},
    "under_review": {"reviewed", "revision_required"},
    "reviewed": set(),
}


@router.get("")
async def list_activities(current_user=Depends(require_roles("student", "faculty", "admin"))):
    db = get_db()
    activities = await db.activities.find({"is_active": True}).to_list(length=100)
    sub_map = {}
    if current_user.get("role") == "student":
        subs = await db.activity_submissions.find(
            {"user_id": to_object_id(current_user["id"], "user_id")}
        ).to_list(length=100)
        sub_map = {str(s["activity_id"]): serialize_doc(s) for s in subs}

    items = []
    for act in activities:
        doc = serialize_doc(act)
        doc["my_submission"] = sub_map.get(doc["id"])
        items.append(doc)
    return success_response({"activities": items})


@router.get("/submissions/queue")
async def submissions_queue(
    status: Optional[str] = None,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    query = {"status": {"$ne": "draft"}}
    if status:
        query["status"] = status

    subs = await db.activity_submissions.find(query).sort("updated_at", -1).to_list(length=200)
    enriched = []
    for sub in subs:
        student = await db.users.find_one({"_id": sub["user_id"]})
        activity = await db.activities.find_one({"_id": sub["activity_id"]})
        doc = serialize_doc(sub)
        doc["student_name"] = student.get("full_name", "Unknown") if student else "Unknown"
        doc["student_usn"] = student.get("usn", "—") if student else "—"
        doc["activity_title"] = activity.get("title", "Activity") if activity else "Activity"
        doc["activity_rubric"] = activity.get("rubric", []) if activity else []
        enriched.append(doc)
    return success_response({"submissions": enriched})


@router.get("/{activity_id}")
async def get_activity(activity_id: str, current_user=Depends(require_roles("student", "faculty", "admin"))):
    db = get_db()
    act = await db.activities.find_one({"_id": to_object_id(activity_id, "activity_id"), "is_active": True})
    if not act:
        raise AppError("ACTIVITY_NOT_FOUND", "Practical activity not found.", status_code=404)
    doc = serialize_doc(act)
    if current_user.get("role") == "student":
        sub = await db.activity_submissions.find_one(
            {
                "user_id": to_object_id(current_user["id"], "user_id"),
                "activity_id": act["_id"],
            }
        )
        doc["my_submission"] = serialize_doc(sub)
    return success_response({"activity": doc})


@router.post("/{activity_id}/submissions", status_code=201)
async def submit_activity(
    activity_id: str,
    response_text: str = Form(...),
    action: str = Form("submitted"),
    attachment: Optional[UploadFile] = File(default=None),
    current_user=Depends(require_roles("student")),
):
    if action not in ("draft", "submitted"):
        raise AppError("INVALID_ACTION", "Action must be 'draft' or 'submitted'.", status_code=400)
    if len(response_text.strip()) < 15:
        raise AppError("RESPONSE_TOO_SHORT", "Please write at least 15 characters for your response.", status_code=400)

    db = get_db()
    act_oid = to_object_id(activity_id, "activity_id")
    user_oid = to_object_id(current_user["id"], "user_id")
    act = await db.activities.find_one({"_id": act_oid, "is_active": True})
    if not act:
        raise AppError("ACTIVITY_NOT_FOUND", "Practical activity not found.", status_code=404)

    existing = await db.activity_submissions.find_one({"user_id": user_oid, "activity_id": act_oid})
    current_status = existing.get("status") if existing else None
    if action not in ALLOWED_TRANSITIONS.get(current_status, set()):
        raise AppError(
            "INVALID_STATE_TRANSITION",
            f"Cannot transition submission from '{current_status}' to '{action}'.",
            status_code=409,
        )

    attachment_meta = existing.get("attachment") if existing else None
    if attachment is not None and attachment.filename:
        raw = await attachment.read()
        max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
        if len(raw) > max_bytes:
            raise AppError("FILE_TOO_LARGE", f"Attachment exceeds {settings.MAX_UPLOAD_MB} MB limit.", status_code=400)
        safe_ext = Path(attachment.filename).suffix[:12]
        stored_name = f"{uuid.uuid4().hex}{safe_ext}"
        dest = settings.upload_path / stored_name
        dest.write_bytes(raw)
        attachment_meta = {
            "original_name": attachment.filename,
            "stored_name": stored_name,
            "size_bytes": len(raw),
        }

    now = datetime.now(timezone.utc)
    update_fields = {
        "user_id": user_oid,
        "activity_id": act_oid,
        "activity_title": act["title"],
        "category": act["category"],
        "response_text": response_text.strip(),
        "attachment": attachment_meta,
        "status": action,
        "updated_at": now,
    }
    if action == "submitted":
        update_fields["submitted_at"] = now

    await db.activity_submissions.update_one(
        {"user_id": user_oid, "activity_id": act_oid},
        {"$set": update_fields, "$setOnInsert": {"created_at": now}},
        upsert=True,
    )
    saved = await db.activity_submissions.find_one({"user_id": user_oid, "activity_id": act_oid})

    if action == "submitted":
        await award_points(
            db,
            current_user["id"],
            event_key=f"activity:{activity_id}:submitted",
            points=30,
            reason=f"Submitted practical challenge: {act['title']}",
            category="activities",
        )

    return success_response({"submission": serialize_doc(saved)})


@router.patch("/submissions/{submission_id}/review")
async def review_submission(
    submission_id: str,
    body: ActivityReviewRequest,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    sub_oid = to_object_id(submission_id, "submission_id")
    sub = await db.activity_submissions.find_one({"_id": sub_oid})
    if not sub:
        raise AppError("SUBMISSION_NOT_FOUND", "Activity submission not found.", status_code=404)

    current_status = sub.get("status")
    if body.status not in ALLOWED_TRANSITIONS.get(current_status, set()):
        raise AppError(
            "INVALID_STATE_TRANSITION",
            f"Cannot transition submission from '{current_status}' to '{body.status}'.",
            status_code=409,
        )

    scores = list(body.rubric_scores.values())
    total_score = round(sum(scores) / len(scores), 2) if scores else 0.0
    total_score = max(0.0, min(100.0, total_score))
    now = datetime.now(timezone.utc)

    await db.activity_submissions.update_one(
        {"_id": sub_oid},
        {
            "$set": {
                "status": body.status,
                "rubric_scores": body.rubric_scores,
                "total_score": total_score,
                "feedback": body.feedback.strip(),
                "reviewed_by": to_object_id(current_user["id"], "user_id"),
                "reviewed_by_name": current_user["full_name"],
                "reviewed_at": now,
                "updated_at": now,
            }
        },
    )

    student_id = str(sub["user_id"])
    await create_notification(
        db,
        user_id=student_id,
        title="Practical Activity Reviewed",
        message=f"Your submission for '{sub.get('activity_title', 'Activity')}' was marked {body.status.replace('_', ' ')} ({total_score}%).",
        kind="success" if body.status == "reviewed" else "warning",
        link="/student/activities",
    )
    if body.status == "reviewed":
        await award_points(
            db,
            student_id,
            event_key=f"activity:{sub['activity_id']}:reviewed",
            points=20,
            reason=f"Activity graded ({total_score}%): {sub.get('activity_title', 'Activity')}",
            category="activities",
        )

    updated = await db.activity_submissions.find_one({"_id": sub_oid})
    return success_response({"submission": serialize_doc(updated)})
