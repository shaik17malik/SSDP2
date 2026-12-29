from datetime import datetime, timezone
from pathlib import Path
import random
from typing import Any, Dict, List, Optional
import uuid
from fastapi import APIRouter, Depends, File, Query, UploadFile

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_optional_user, require_roles
from app.core.errors import AppError
from app.schemas.assessments import (
    AssessmentConfigUpdateRequest,
    AssessmentSubmitRequest,
    QuestionBankCreateRequest,
    QuestionBankUpdateRequest,
)
from app.services.gamification import award_points
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_doc, serialize_list, success_response

router = APIRouter(prefix="/assessments", tags=["Independent Assessments"])

SECTIONS = ["Quantitative Aptitude", "Logical Reasoning", "Verbal Ability"]


def _shuffle_options(options: List[str], correct_index: int) -> tuple[List[str], int]:
    """Shuffle option order unless options reference positional choices like 'All of the above'."""
    lower_opts = [o.lower() for o in options]
    if any(tok in o for o in lower_opts for tok in ("none of these", "all of the above", "both a and b")):
        return list(options), correct_index
    indexed = list(enumerate(options))
    random.shuffle(indexed)
    new_options = [text for _, text in indexed]
    new_correct = next(i for i, (orig_idx, _) in enumerate(indexed) if orig_idx == correct_index)
    return new_options, new_correct


def _pick_by_difficulty(pool: List[dict], count: int, diff_dist: Dict[str, int]) -> List[dict]:
    if len(pool) <= count:
        picked = list(pool)
        random.shuffle(picked)
        return picked

    easy_p = [q for q in pool if q.get("difficulty") == "Easy"]
    inter_p = [q for q in pool if q.get("difficulty") == "Intermediate"]
    adv_p = [q for q in pool if q.get("difficulty") == "Advanced"]

    e_pct = max(0, int(diff_dist.get("Easy", 33)))
    i_pct = max(0, int(diff_dist.get("Intermediate", 34)))
    a_pct = max(0, int(diff_dist.get("Advanced", 33)))
    tot_pct = max(1, e_pct + i_pct + a_pct)

    e_target = round(count * (e_pct / tot_pct))
    i_target = round(count * (i_pct / tot_pct))
    a_target = max(0, count - e_target - i_target)

    picked = []
    used_ids = set()
    for bucket, target in ((easy_p, e_target), (inter_p, i_target), (adv_p, a_target)):
        random.shuffle(bucket)
        take = bucket[:target]
        for q in take:
            used_ids.add(str(q["_id"]))
        picked.extend(take)

    if len(picked) < count:
        remaining = [q for q in pool if str(q["_id"]) not in used_ids]
        random.shuffle(remaining)
        picked.extend(remaining[: count - len(picked)])

    random.shuffle(picked)
    return picked[:count]


@router.get("")
async def list_assessments(current_user=Depends(get_optional_user)):
    db = get_db()
    docs = await db.assessments.find({"is_active": True}).sort("order", 1).to_list(length=20)
    bank_counts = {}
    for sec in SECTIONS:
        bank_counts[sec] = await db.question_bank.count_documents({"section": sec, "is_active": True})
    bank_counts["Combined"] = sum(bank_counts.values())

    attempts_map: Dict[str, List[dict]] = {}
    active_sessions_set = set()
    if current_user and current_user.get("role") == "student":
        user_oid = to_object_id(current_user["id"], "user_id")
        attempts = (
            await db.assessment_attempts.find({"user_id": user_oid})
            .sort("created_at", -1)
            .to_list(length=100)
        )
        for att in attempts:
            attempts_map.setdefault(str(att["assessment_id"]), []).append(att)

        active_sessions = await db.active_assessment_sessions.find({"user_id": user_oid}).to_list(length=20)
        active_sessions_set = {str(s["assessment_id"]) for s in active_sessions}

    items = []
    for doc in docs:
        item = serialize_doc(doc)
        item["question_bank_size"] = bank_counts.get(doc.get("category"), 0)
        user_atts = attempts_map.get(item["id"], [])
        item["attempts_count"] = len(user_atts)
        item["latest_accuracy"] = user_atts[0]["accuracy_percent"] if user_atts else None
        item["latest_score"] = (
            f"{user_atts[0]['marks_obtained']}/{user_atts[0]['total_marks']}" if user_atts else None
        )
        item["status"] = (
            "in_progress"
            if item["id"] in active_sessions_set
            else ("completed" if user_atts else "pending")
        )
        items.append(item)

    return success_response({"assessments": items})


@router.get("/attempts/history")
async def attempts_history(current_user=Depends(require_roles("student"))):
    db = get_db()
    attempts = (
        await db.assessment_attempts.find({"user_id": to_object_id(current_user["id"], "user_id")})
        .sort("created_at", -1)
        .to_list(length=100)
    )
    return success_response({"attempts": serialize_list(attempts)})


@router.get("/question-bank")
async def list_question_bank(
    section: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    module_name: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    query: Dict[str, Any] = {"is_active": True}
    if section:
        query["section"] = section
    if difficulty:
        query["difficulty"] = difficulty
    if module_name:
        query["module_name"] = module_name

    docs = await db.question_bank.find(query).sort("created_at", -1).to_list(length=500)
    if search:
        s = search.strip().lower()
        docs = [d for d in docs if s in d.get("question_text", "").lower() or s in d.get("module_name", "").lower()]

    counts = {sec: await db.question_bank.count_documents({"section": sec, "is_active": True}) for sec in SECTIONS}
    return success_response({"questions": serialize_list(docs[:limit]), "counts": counts})


@router.post("/question-bank", status_code=201)
async def create_bank_question(
    body: QuestionBankCreateRequest,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    now = datetime.now(timezone.utc)
    doc = {
        "section": body.section,
        "module_name": body.module_name.strip(),
        "question_text": body.question_text.strip(),
        "options": [o.strip() for o in body.options],
        "correct_index": body.correct_index,
        "explanation": body.explanation.strip(),
        "difficulty": body.difficulty,
        "marks": body.marks,
        "image_url": body.image_url,
        "created_by": to_object_id(current_user["id"], "user_id"),
        "is_active": True,
        "created_at": now,
        "updated_at": now,
    }
    res = await db.question_bank.insert_one(doc)
    doc["_id"] = res.inserted_id
    return success_response({"question": serialize_doc(doc)})


@router.patch("/question-bank/{question_id}")
async def update_bank_question(
    question_id: str,
    body: QuestionBankUpdateRequest,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    oid = to_object_id(question_id, "question_id")
    if not await db.question_bank.find_one({"_id": oid}):
        raise AppError("QUESTION_NOT_FOUND", "Question not found.", status_code=404)
    updates = {k: v for k, v in body.model_dump(exclude_none=True).items()}
    updates["updated_at"] = datetime.now(timezone.utc)
    await db.question_bank.update_one({"_id": oid}, {"$set": updates})
    updated = await db.question_bank.find_one({"_id": oid})
    return success_response({"question": serialize_doc(updated)})


@router.delete("/question-bank/{question_id}")
async def delete_bank_question(
    question_id: str,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    oid = to_object_id(question_id, "question_id")
    await db.question_bank.update_one({"_id": oid}, {"$set": {"is_active": False}})
    return success_response({"deleted": True})


@router.post("/upload-image", status_code=201)
async def upload_question_image(
    file: UploadFile = File(...),
    current_user=Depends(require_roles("faculty", "admin")),
):
    raw = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(raw) > max_bytes:
        raise AppError("FILE_TOO_LARGE", f"Image exceeds {settings.MAX_UPLOAD_MB} MB limit.", status_code=400)
    ext = Path(file.filename or "img.png").suffix[:10] or ".png"
    stored = f"qimg_{uuid.uuid4().hex}{ext}"
    (settings.upload_path / stored).write_bytes(raw)
    return success_response({"url": f"/uploads/{stored}", "filename": file.filename})


@router.post("/{assessment_id}/upload-paper", status_code=201)
async def upload_pdf_question_paper(
    assessment_id: str,
    file: UploadFile = File(...),
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    oid = to_object_id(assessment_id, "assessment_id")
    if not await db.assessments.find_one({"_id": oid}):
        raise AppError("ASSESSMENT_NOT_FOUND", "Assessment not found.", status_code=404)
    raw = await file.read()
    max_bytes = settings.MAX_UPLOAD_MB * 1024 * 1024
    if len(raw) > max_bytes:
        raise AppError("FILE_TOO_LARGE", f"PDF exceeds {settings.MAX_UPLOAD_MB} MB limit.", status_code=400)
    stored = f"paper_{uuid.uuid4().hex}.pdf"
    (settings.upload_path / stored).write_bytes(raw)
    paper_meta = {"original_name": file.filename, "url": f"/uploads/{stored}"}
    await db.assessments.update_one({"_id": oid}, {"$set": {"pdf_paper": paper_meta}})
    return success_response({"pdf_paper": paper_meta})


@router.put("/{assessment_id}/config")
async def update_assessment_config(
    assessment_id: str,
    body: AssessmentConfigUpdateRequest,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    oid = to_object_id(assessment_id, "assessment_id")
    existing = await db.assessments.find_one({"_id": oid})
    if not existing:
        raise AppError("ASSESSMENT_NOT_FOUND", "Assessment not found.", status_code=404)

    updates = body.model_dump(exclude_none=True)
    updates["total_marks"] = body.question_count * body.marks_per_question
    updates["updated_at"] = datetime.now(timezone.utc)
    await db.assessments.update_one({"_id": oid}, {"$set": updates})
    updated = await db.assessments.find_one({"_id": oid})
    return success_response({"assessment": serialize_doc(updated)})


@router.post("/{assessment_id}/start")
async def start_assessment(
    assessment_id: str,
    current_user=Depends(require_roles("student")),
):
    db = get_db()
    assess_oid = to_object_id(assessment_id, "assessment_id")
    user_oid = to_object_id(current_user["id"], "user_id")

    doc = await db.assessments.find_one({"_id": assess_oid, "is_active": True})
    if not doc:
        raise AppError("ASSESSMENT_NOT_FOUND", "Assessment not found.", status_code=404)

    duration_seconds = int(doc.get("duration_minutes", 30)) * 60
    now = datetime.now(timezone.utc)

    # Check if student has an active unsubmitted session -> resume same question set!
    existing_session = await db.active_assessment_sessions.find_one(
        {"user_id": user_oid, "assessment_id": assess_oid}
    )
    if existing_session:
        started_at = existing_session["started_at"]
        if started_at.tzinfo is None:
            started_at = started_at.replace(tzinfo=timezone.utc)
        elapsed = int((now - started_at).total_seconds())
        remaining = duration_seconds - elapsed
        if remaining > 10:
            sanitized_resume = [
                {
                    "id": q["id"],
                    "section": q["section"],
                    "module_name": q["module_name"],
                    "question_text": q["question_text"],
                    "options": q["options"],
                    "difficulty": q["difficulty"],
                    "marks": q["marks"],
                    "image_url": q.get("image_url"),
                }
                for q in existing_session["questions"]
            ]
            return success_response(
                {
                    "attempt_token": existing_session["attempt_token"],
                    "assessment": serialize_doc(doc),
                    "duration_seconds": duration_seconds,
                    "remaining_seconds": remaining,
                    "resumed": True,
                    "questions": sanitized_resume,
                }
            )
        await db.active_assessment_sessions.delete_one({"_id": existing_session["_id"]})

    q_count = int(doc.get("question_count", 30))
    diff_dist = doc.get("difficulty_distribution", {"Easy": 33, "Intermediate": 34, "Advanced": 33})
    category = doc.get("category")

    selected: List[dict] = []
    if category == "Combined":
        sec_dist = doc.get("section_distribution") or {
            "Quantitative Aptitude": 10,
            "Logical Reasoning": 10,
            "Verbal Ability": 10,
        }
        total_dist = sum(int(v) for v in sec_dist.values()) or 30
        for sec in SECTIONS:
            share = max(1, round(q_count * (int(sec_dist.get(sec, 10)) / total_dist)))
            pool = await db.question_bank.find({"section": sec, "is_active": True}).to_list(length=300)
            selected.extend(_pick_by_difficulty(pool, share, diff_dist))
        selected = selected[:q_count]
        random.shuffle(selected)
    else:
        pool = await db.question_bank.find({"section": category, "is_active": True}).to_list(length=300)
        selected = _pick_by_difficulty(pool, q_count, diff_dist)

    if not selected:
        raise AppError("EMPTY_QUESTION_BANK", "No active questions available for this assessment.", status_code=400)

    marks_override = int(doc.get("marks_per_question", 1))
    session_questions = []
    sanitized = []
    for q in selected:
        shuffled_opts, new_correct = _shuffle_options(q["options"], int(q["correct_index"]))
        q_marks = marks_override if marks_override > 1 else int(q.get("marks", 1))
        qid = str(q["_id"])
        session_questions.append(
            {
                "id": qid,
                "section": q["section"],
                "module_name": q["module_name"],
                "question_text": q["question_text"],
                "options": shuffled_opts,
                "correct_index": new_correct,
                "explanation": q["explanation"],
                "difficulty": q.get("difficulty", "Easy"),
                "marks": q_marks,
                "image_url": q.get("image_url"),
            }
        )
        sanitized.append(
            {
                "id": qid,
                "section": q["section"],
                "module_name": q["module_name"],
                "question_text": q["question_text"],
                "options": shuffled_opts,
                "difficulty": q.get("difficulty", "Easy"),
                "marks": q_marks,
                "image_url": q.get("image_url"),
            }
        )

    attempt_token = uuid.uuid4().hex
    await db.active_assessment_sessions.insert_one(
        {
            "user_id": user_oid,
            "assessment_id": assess_oid,
            "attempt_token": attempt_token,
            "questions": session_questions,
            "started_at": now,
        }
    )

    return success_response(
        {
            "attempt_token": attempt_token,
            "assessment": serialize_doc(doc),
            "duration_seconds": duration_seconds,
            "remaining_seconds": duration_seconds,
            "resumed": False,
            "questions": sanitized,
        }
    )


@router.post("/{assessment_id}/submit", status_code=201)
async def submit_assessment(
    assessment_id: str,
    body: AssessmentSubmitRequest,
    current_user=Depends(require_roles("student")),
):
    db = get_db()
    assess_oid = to_object_id(assessment_id, "assessment_id")
    user_oid = to_object_id(current_user["id"], "user_id")

    doc = await db.assessments.find_one({"_id": assess_oid, "is_active": True})
    if not doc:
        raise AppError("ASSESSMENT_NOT_FOUND", "Assessment not found.", status_code=404)

    session_doc = await db.active_assessment_sessions.find_one(
        {"user_id": user_oid, "assessment_id": assess_oid}
    )

    session_q_map: Dict[str, dict] = {}
    if session_doc:
        session_q_map = {q["id"]: q for q in session_doc.get("questions", [])}

    q_ids = body.question_ids or list(session_q_map.keys()) or list(body.answers.keys())
    if not q_ids:
        raise AppError("NO_QUESTIONS", "No questions provided in submission.", status_code=400)

    # Fallback to question_bank if session wasn't present
    if not session_q_map:
        q_oids = [to_object_id(qid, "question_id") for qid in q_ids]
        q_docs = await db.question_bank.find({"_id": {"$in": q_oids}}).to_list(length=200)
        session_q_map = {str(q["_id"]): q for q in q_docs}

    marks_override = int(doc.get("marks_per_question", 1))
    total_questions = len(q_ids)
    attempted_count = 0
    correct_count = 0
    incorrect_count = 0
    total_marks = 0
    marks_obtained = 0
    question_results = []
    section_breakdown: Dict[str, Dict[str, int]] = {}
    topic_breakdown: Dict[str, Dict[str, int]] = {}

    for qid in q_ids:
        q = session_q_map.get(qid)
        if not q:
            continue
        q_marks = int(q.get("marks", marks_override))
        total_marks += q_marks
        sec = q["section"]
        mod_name = q["module_name"]
        section_breakdown.setdefault(sec, {"total": 0, "correct": 0})
        section_breakdown[sec]["total"] += 1
        topic_breakdown.setdefault(mod_name, {"total": 0, "correct": 0})
        topic_breakdown[mod_name]["total"] += 1

        sel = body.answers.get(qid)
        is_attempted = sel is not None
        is_correct = is_attempted and int(sel) == int(q["correct_index"])
        if is_attempted:
            attempted_count += 1
            if is_correct:
                correct_count += 1
                marks_obtained += q_marks
                section_breakdown[sec]["correct"] += 1
                topic_breakdown[mod_name]["correct"] += 1
            else:
                incorrect_count += 1
                await db.mistake_notebook.update_one(
                    {"user_id": user_oid, "question_text": q["question_text"]},
                    {
                        "$set": {
                            "user_id": user_oid,
                            "section": sec,
                            "topic": mod_name,
                            "question_text": q["question_text"],
                            "options": q["options"],
                            "selected_index": sel,
                            "correct_index": q["correct_index"],
                            "explanation": q["explanation"],
                            "attempted_at": datetime.now(timezone.utc),
                        }
                    },
                    upsert=True,
                )

        question_results.append(
            {
                "question_id": qid,
                "section": sec,
                "module_name": mod_name,
                "difficulty": q.get("difficulty", "Easy"),
                "question_text": q["question_text"],
                "options": q["options"],
                "selected_index": sel,
                "correct_index": q["correct_index"],
                "is_correct": is_correct,
                "marks": q_marks,
                "explanation": q["explanation"],
            }
        )

    unanswered_count = max(0, total_questions - attempted_count)
    accuracy_percent = round((correct_count / total_questions) * 100.0, 2) if total_questions else 0.0

    performance_level = (
        "Excellent" if accuracy_percent >= 80
        else "Proficient" if accuracy_percent >= 60
        else "Developing" if accuracy_percent >= 40
        else "Needs Improvement"
    )
    weak_areas = [
        topic
        for topic, stats in topic_breakdown.items()
        if stats["total"] > 0 and (stats["correct"] / stats["total"]) < 0.6
    ]
    strong_areas = [
        topic
        for topic, stats in topic_breakdown.items()
        if stats["total"] > 0 and (stats["correct"] / stats["total"]) >= 0.7
    ]

    now = datetime.now(timezone.utc)
    attempt_doc = {
        "user_id": user_oid,
        "assessment_id": assess_oid,
        "assessment_title": doc["title"],
        "category": doc["category"],
        "question_ids": q_ids,
        "answers": body.answers,
        "total_questions": total_questions,
        "attempted_count": attempted_count,
        "correct_count": correct_count,
        "incorrect_count": incorrect_count,
        "unanswered_count": unanswered_count,
        "total_marks": total_marks,
        "marks_obtained": marks_obtained,
        "accuracy_percent": accuracy_percent,
        "performance_level": performance_level,
        "section_breakdown": section_breakdown,
        "topic_breakdown": topic_breakdown,
        "weak_areas": weak_areas,
        "strong_areas": strong_areas,
        "time_taken_seconds": body.time_taken_seconds,
        "auto_submitted": body.auto_submitted,
        "question_results": question_results,
        "created_at": now,
    }
    res = await db.assessment_attempts.insert_one(attempt_doc)
    attempt_doc["_id"] = res.inserted_id

    if session_doc:
        await db.active_assessment_sessions.delete_one({"_id": session_doc["_id"]})

    await award_points(
        db,
        current_user["id"],
        event_key=f"assessment:{assessment_id}:{attempt_doc['_id']}",
        points=35,
        reason=f"Completed {doc['title']} ({accuracy_percent}%)",
        category="assessments",
    )

    return success_response({"attempt": serialize_doc(attempt_doc)})
