from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Optional
import uuid
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import require_roles
from app.core.errors import AppError
from app.schemas.homework import HomeworkCreateRequest, HomeworkEvaluateRequest
from app.services.gamification import award_points
from app.services.notifications import create_notification
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_doc, success_response

router = APIRouter(prefix="/homework", tags=["Module Homework"])


@router.get("")
async def list_homework(
    module_id: Optional[str] = Query(default=None),
    current_user=Depends(require_roles("student", "faculty", "admin")),
):
    db = get_db()
    query = {"is_active": True}
    if module_id:
        query["module_id"] = to_object_id(module_id, "module_id")

    homeworks = await db.homework_assignments.find(query).sort("due_date", 1).to_list(length=200)
    if current_user["role"] == "student":
        user_oid = to_object_id(current_user["id"], "user_id")
        subs = await db.homework_submissions.find({"user_id": user_oid}).to_list(length=200)
        sub_map = {str(s["homework_id"]): serialize_doc(s) for s in subs}
        items = []
        for hw in homeworks:
            doc = serialize_doc(hw)
            sub = sub_map.get(doc["id"])
            if not sub:
                doc["objective_questions"] = [
                    {"id": q["id"], "question": q["question"], "options": q["options"], "marks": q.get("marks", 2)}
                    for q in hw.get("objective_questions", [])
                ]
            doc["my_submission"] = sub
            doc["status"] = sub["status"] if sub else "pending"
            items.append(doc)
        return success_response({"homework": items})

    # Faculty / Admin view includes submission counts
    items = []
    for hw in homeworks:
        doc = serialize_doc(hw)
        doc["submissions_count"] = await db.homework_submissions.count_documents({"homework_id": hw["_id"]})
        items.append(doc)
    return success_response({"homework": items})


@router.get("/submissions/queue")
async def homework_submissions_queue(
    status: Optional[str] = Query(default=None),
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    query = {}
    if status:
        query["status"] = status
    subs = await db.homework_submissions.find(query).sort("submitted_at", -1).to_list(length=200)
    enriched = []
    for sub in subs:
        student = await db.users.find_one({"_id": sub["user_id"]})
        hw = await db.homework_assignments.find_one({"_id": sub["homework_id"]})
        doc = serialize_doc(sub)
        doc["student_name"] = student.get("full_name", "Student") if student else "Student"
        doc["student_usn"] = student.get("usn", "—") if student else "—"
        doc["homework_title"] = hw.get("title", "Homework") if hw else "Homework"
        doc["max_marks"] = hw.get("max_marks", 20) if hw else 20
        enriched.append(doc)
    return success_response({"submissions": enriched})


@router.post("", status_code=201)
async def create_homework(
    body: HomeworkCreateRequest,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    mod_oid = to_object_id(body.module_id, "module_id")
    mod = await db.modules.find_one({"_id": mod_oid})
    if not mod:
        raise AppError("MODULE_NOT_FOUND", "Target module not found.", status_code=404)

    now = datetime.now(timezone.utc)
    hw_doc = {
        "module_id": mod_oid,
        "module_title": mod["title"],
        "section": mod.get("section", ""),
        "title": body.title.strip(),
        "instructions": body.instructions.strip(),
        "due_date": body.due_date,
        "max_marks": body.max_marks,
        "objective_questions": [q.model_dump() for q in body.objective_questions],
        "created_by": to_object_id(current_user["id"], "user_id"),
        "created_by_name": current_user["full_name"],
        "is_active": True,
        "created_at": now,
    }
    res = await db.homework_assignments.insert_one(hw_doc)
    hw_doc["_id"] = res.inserted_id
    return success_response({"homework": serialize_doc(hw_doc)})


@router.post("/{homework_id}/submit", status_code=201)
async def submit_homework(
    homework_id: str,
    written_response: str = Form(default=""),
    objective_answers_json: str = Form(default="{}"),
    attachment: Optional[UploadFile] = File(default=None),
    current_user=Depends(require_roles("student")),
):
    db = get_db()
    hw_oid = to_object_id(homework_id, "homework_id")
    user_oid = to_object_id(current_user["id"], "user_id")
    hw = await db.homework_assignments.find_one({"_id": hw_oid, "is_active": True})
    if not hw:
        raise AppError("HOMEWORK_NOT_FOUND", "Homework assignment not found.", status_code=404)

    try:
        objective_answers = json.loads(objective_answers_json or "{}")
    except json.JSONDecodeError:
        objective_answers = {}

    obj_qs = hw.get("objective_questions", [])
    if not obj_qs and len(written_response.strip()) < 10 and not (attachment and attachment.filename):
        raise AppError("EMPTY_SUBMISSION", "Please provide a written response or file attachment.", status_code=400)

    attachment_meta = None
    if attachment is not None and attachment.filename:
        raw = await attachment.read()
        max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
        if len(raw) > max_bytes:
            raise AppError("FILE_TOO_LARGE", f"Attachment exceeds {settings.MAX_UPLOAD_MB} MB limit.", status_code=400)
        safe_ext = Path(attachment.filename).suffix[:12]
        stored_name = f"{uuid.uuid4().hex}{safe_ext}"
        (settings.upload_path / stored_name).write_bytes(raw)
        attachment_meta = {
            "original_name": attachment.filename,
            "stored_name": stored_name,
            "url": f"/uploads/{stored_name}",
        }

    # Automatic evaluation for objective homework questions
    auto_score = 0.0
    objective_max = sum(int(q.get("marks", 2)) for q in obj_qs)
    objective_feedback = []
    for q in obj_qs:
        qid = q["id"]
        sel = objective_answers.get(qid)
        is_ok = sel is not None and int(sel) == int(q["correct_index"])
        if is_ok:
            auto_score += float(q.get("marks", 2))
        objective_feedback.append(
            {
                "question_id": qid,
                "question": q.get("question", ""),
                "options": q.get("options", []),
                "selected_index": sel,
                "correct_index": q["correct_index"],
                "is_correct": is_ok,
                "explanation": q.get("explanation", ""),
            }
        )

    purely_objective = bool(obj_qs) and not written_response.strip() and not attachment_meta
    status = "evaluated" if purely_objective else "submitted"
    now = datetime.now(timezone.utc)

    sub_fields = {
        "homework_id": hw_oid,
        "homework_title": hw["title"],
        "module_id": hw["module_id"],
        "section": hw.get("section", ""),
        "user_id": user_oid,
        "written_response": written_response.strip(),
        "objective_answers": objective_answers,
        "objective_feedback": objective_feedback,
        "auto_score": auto_score,
        "objective_max": objective_max,
        "marks_awarded": auto_score if purely_objective else None,
        "feedback": "Auto-evaluated objective homework." if purely_objective else "Submitted for faculty evaluation.",
        "attachment": attachment_meta,
        "status": status,
        "submitted_at": now,
        "updated_at": now,
    }
    if purely_objective:
        sub_fields["evaluated_at"] = now

    await db.homework_submissions.update_one(
        {"user_id": user_oid, "homework_id": hw_oid},
        {"$set": sub_fields, "$setOnInsert": {"created_at": now}},
        upsert=True,
    )

    # Mark homework_completed on module_progress
    await db.module_progress.update_one(
        {"user_id": user_oid, "module_id": hw["module_id"]},
        {
            "$set": {"homework_completed": True, "updated_at": now},
            "$setOnInsert": {
                "completed_concepts": [],
                "viewed_intro": False,
                "viewed_formulas": False,
                "viewed_examples": False,
                "practice_completed": False,
                "practice_accuracy": 0.0,
                "completion_percent": 20.0,
                "is_completed": False,
                "created_at": now,
            },
        },
        upsert=True,
    )

    await award_points(
        db,
        current_user["id"],
        event_key=f"homework:{homework_id}:submit",
        points=25,
        reason=f"Submitted homework: {hw['title']}",
        category="homework",
    )

    saved = await db.homework_submissions.find_one({"user_id": user_oid, "homework_id": hw_oid})
    return success_response({"submission": serialize_doc(saved)})


@router.patch("/submissions/{submission_id}/evaluate")
async def evaluate_homework(
    submission_id: str,
    body: HomeworkEvaluateRequest,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    sub_oid = to_object_id(submission_id, "submission_id")
    sub = await db.homework_submissions.find_one({"_id": sub_oid})
    if not sub:
        raise AppError("SUBMISSION_NOT_FOUND", "Homework submission not found.", status_code=404)

    now = datetime.now(timezone.utc)
    await db.homework_submissions.update_one(
        {"_id": sub_oid},
        {
            "$set": {
                "marks_awarded": body.marks_awarded,
                "feedback": body.feedback.strip(),
                "status": body.status,
                "evaluated_by": to_object_id(current_user["id"], "user_id"),
                "evaluated_by_name": current_user["full_name"],
                "evaluated_at": now,
                "updated_at": now,
            }
        },
    )
    await create_notification(
        db,
        user_id=str(sub["user_id"]),
        title="Homework Evaluated",
        message=f"'{sub.get('homework_title', 'Homework')}' evaluated: {body.marks_awarded} marks.",
        kind="success" if body.status == "evaluated" else "warning",
        link=f"/student/modules/{sub['module_id']}",
    )
    updated = await db.homework_submissions.find_one({"_id": sub_oid})
    return success_response({"submission": serialize_doc(updated)})
