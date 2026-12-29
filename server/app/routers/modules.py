from datetime import datetime, timezone
import re
from typing import Optional
from fastapi import APIRouter, Depends, Query

from app.core.database import get_db
from app.core.deps import get_optional_user, require_roles
from app.core.errors import AppError
from app.schemas.modules import (
    ModuleCreateRequest,
    ModuleProgressUpdateRequest,
    ModuleUpdateRequest,
    PracticeSubmitRequest,
    SectionToggleRequest,
)
from app.services.gamification import award_points
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_doc, serialize_list, success_response

router = APIRouter(prefix="/modules", tags=["Soft Skills Modules"])


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "module"


def _compute_completion_percent(mod: dict, prog: Optional[dict], hw_done: bool) -> tuple[float, bool]:
    if not prog:
        return (20.0, False) if hw_done else (0.0, False)
    concepts = mod.get("concepts", [])
    completed_concepts = set(prog.get("completed_concepts", []))
    concept_ratio = (len(completed_concepts) / len(concepts)) if concepts else 1.0
    intro_score = 15.0 if prog.get("viewed_intro") else 0.0
    concept_score = 35.0 * concept_ratio
    examples_score = 15.0 if prog.get("viewed_examples") else 0.0
    practice_score = 20.0 if prog.get("practice_completed") else 0.0
    homework_score = 15.0 if hw_done else 0.0
    total = round(min(100.0, intro_score + concept_score + examples_score + practice_score + homework_score), 1)
    is_done = total >= 85.0 or (concept_ratio >= 1.0 and bool(prog.get("practice_completed")))
    return total, is_done


@router.get("/sections")
async def list_sections(
    include_inactive: bool = Query(default=False),
    current_user=Depends(get_optional_user),
):
    db = get_db()
    query = {}
    if not (include_inactive and current_user and current_user.get("role") in ("faculty", "admin")):
        query["is_active"] = True

    sections = await db.sections.find(query).sort("order", 1).to_list(length=10)
    mod_query = {"is_archived": {"$ne": True}}
    if not (include_inactive and current_user and current_user.get("role") in ("faculty", "admin")):
        mod_query["is_published"] = True
    modules = await db.modules.find(mod_query).to_list(length=300)

    prog_map = {}
    if current_user and current_user.get("role") == "student":
        progs = await db.module_progress.find(
            {"user_id": to_object_id(current_user["id"], "user_id")}
        ).to_list(length=300)
        prog_map = {str(p["module_id"]): p for p in progs}

    items = []
    for sec in sections:
        doc = serialize_doc(sec)
        sec_mods = [m for m in modules if m.get("section") == sec["name"]]
        total_mods = len(sec_mods)
        completed_mods = sum(1 for m in sec_mods if prog_map.get(str(m["_id"]), {}).get("is_completed"))
        pct = (
            round(
                sum(float(prog_map.get(str(m["_id"]), {}).get("completion_percent", 0)) for m in sec_mods)
                / total_mods,
                1,
            )
            if total_mods > 0
            else 0.0
        )
        doc["total_modules"] = total_mods
        doc["completed_modules"] = completed_mods
        doc["progress_percent"] = pct
        items.append(doc)

    return success_response({"sections": items})


@router.patch("/sections/{slug}")
async def update_section(
    slug: str,
    body: SectionToggleRequest,
    current_user=Depends(require_roles("admin")),
):
    db = get_db()
    sec = await db.sections.find_one({"slug": slug})
    if not sec:
        raise AppError("SECTION_NOT_FOUND", "Learning section not found.", status_code=404)
    updates = {k: v for k, v in body.model_dump(exclude_none=True).items()}
    if updates:
        await db.sections.update_one({"_id": sec["_id"]}, {"$set": updates})
    updated = await db.sections.find_one({"_id": sec["_id"]})
    return success_response({"section": serialize_doc(updated)})


@router.get("")
async def list_modules(
    section: Optional[str] = Query(default=None),
    difficulty: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    include_unpublished: bool = Query(default=False),
    current_user=Depends(get_optional_user),
):
    db = get_db()
    query = {"is_archived": {"$ne": True}}
    if not (include_unpublished and current_user and current_user.get("role") in ("faculty", "admin")):
        query["is_published"] = True
    if section:
        query["section"] = section
    if difficulty:
        query["difficulty"] = difficulty

    docs = await db.modules.find(query).sort("order", 1).to_list(length=300)
    if search:
        s = search.strip().lower()
        docs = [
            d
            for d in docs
            if s in d.get("title", "").lower()
            or s in d.get("description", "").lower()
            or s in d.get("section", "").lower()
        ]

    progress_map = {}
    if current_user and current_user.get("role") == "student":
        prog_docs = await db.module_progress.find(
            {"user_id": to_object_id(current_user["id"], "user_id")}
        ).to_list(length=300)
        progress_map = {str(p["module_id"]): p for p in prog_docs}

    items = []
    for d in docs:
        item = serialize_doc(d)
        prog = progress_map.get(item["id"])
        item["completion_percent"] = prog.get("completion_percent", 0) if prog else 0
        item["is_completed"] = prog.get("is_completed", False) if prog else False
        item["practice_accuracy"] = prog.get("practice_accuracy", 0) if prog else 0
        item["concepts_count"] = len(d.get("concepts", []))
        item["examples_count"] = len(d.get("solved_examples", []))
        item["practice_count"] = len(d.get("practice_questions", []))
        items.append(item)

    return success_response({"modules": items})


@router.get("/{module_id}")
async def get_module(module_id: str, current_user=Depends(get_optional_user)):
    db = get_db()
    mod = await db.modules.find_one({"_id": to_object_id(module_id, "module_id")})
    if not mod or mod.get("is_archived"):
        raise AppError("MODULE_NOT_FOUND", "Learning module not found.", status_code=404)
    if not mod.get("is_published", True):
        if not current_user or current_user.get("role") not in ("faculty", "admin"):
            raise AppError("MODULE_NOT_FOUND", "Learning module not found.", status_code=404)

    doc = serialize_doc(mod)
    # Sanitize practice correct answers for students unless faculty/admin
    is_staff = current_user and current_user.get("role") in ("faculty", "admin")
    if not is_staff:
        doc["practice_questions"] = [
            {
                "id": q["id"],
                "difficulty": q.get("difficulty", "Easy"),
                "question": q["question"],
                "options": q["options"],
            }
            for q in mod.get("practice_questions", [])
        ]

    # Load homework assigned to this module; auto-provision 15-Q 6-min homework if missing
    homeworks = await db.homework_assignments.find({"module_id": mod["_id"], "is_active": True}).to_list(length=30)
    if not homeworks:
        bank_qs = await db.question_bank.find(
            {"section": mod["section"], "is_active": True}
        ).to_list(length=60)
        pool = []
        for idx, pq in enumerate(mod.get("practice_questions", []), start=1):
            pool.append(
                {
                    "id": f"hw-p-{idx}",
                    "question": pq["question"],
                    "options": pq["options"],
                    "correct_index": int(pq.get("correct_index", 0)),
                    "explanation": pq.get("explanation", "Review the module concepts and formulas."),
                    "marks": 1,
                }
            )
        for idx, bq in enumerate(bank_qs, start=len(pool) + 1):
            if len(pool) >= 15:
                break
            pool.append(
                {
                    "id": f"hw-b-{idx}",
                    "question": bq["question_text"],
                    "options": bq["options"],
                    "correct_index": int(bq.get("correct_index", 0)),
                    "explanation": bq.get("explanation", "Apply the section formula or rule."),
                    "marks": 1,
                }
            )
        if pool:
            from datetime import timedelta
            now_hw = datetime.now(timezone.utc)
            hw_doc = {
                "module_id": mod["_id"],
                "section": mod["section"],
                "title": f"6-Minute Homework: {mod['title']}",
                "instructions": f"Complete all {len(pool)} questions within the 6-minute timer. Answers and explanations unlock after submission.",
                "due_date": (now_hw + timedelta(days=7)).strftime("%Y-%m-%d"),
                "max_marks": len(pool),
                "duration_seconds": 360,
                "objective_questions": pool[:15],
                "created_by": None,
                "is_active": True,
                "created_at": now_hw,
            }
            ins = await db.homework_assignments.insert_one(hw_doc)
            hw_doc["_id"] = ins.inserted_id
            homeworks = [hw_doc]

    hw_items = []
    practice_history = []

    if current_user and current_user.get("role") == "student":
        user_oid = to_object_id(current_user["id"], "user_id")
        prog = await db.module_progress.find_one({"user_id": user_oid, "module_id": mod["_id"]})
        doc["progress"] = serialize_doc(prog) if prog else {
            "completed_concepts": [],
            "viewed_intro": False,
            "viewed_formulas": False,
            "viewed_examples": False,
            "practice_completed": False,
            "practice_accuracy": 0,
            "homework_completed": False,
            "completion_percent": 0,
            "is_completed": False,
        }
        p_attempts = await db.practice_attempts.find(
            {"user_id": user_oid, "module_id": mod["_id"]}
        ).sort("created_at", -1).to_list(length=10)
        practice_history = serialize_list(p_attempts)

        subs = await db.homework_submissions.find(
            {"user_id": user_oid, "module_id": mod["_id"]}
        ).to_list(length=30)
        sub_map = {str(s["homework_id"]): serialize_doc(s) for s in subs}
        for hw in homeworks:
            hdoc = serialize_doc(hw)
            sub = sub_map.get(hdoc["id"])
            if not sub:
                # Hide correct answers until student submits
                hdoc["objective_questions"] = [
                    {"id": q["id"], "question": q["question"], "options": q["options"], "marks": q.get("marks", 2)}
                    for q in hw.get("objective_questions", [])
                ]
            hdoc["my_submission"] = sub
            hw_items.append(hdoc)
    else:
        doc["progress"] = None
        hw_items = serialize_list(homeworks)

    doc["homework"] = hw_items
    doc["practice_history"] = practice_history
    return success_response({"module": doc})


@router.post("", status_code=201)
async def create_module(
    body: ModuleCreateRequest,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    now = datetime.now(timezone.utc)
    base_slug = _slugify(f"{body.section}-{body.title}")
    slug = base_slug
    counter = 1
    while await db.modules.find_one({"slug": slug}):
        counter += 1
        slug = f"{base_slug}-{counter}"

    mod_doc = {
        "title": body.title.strip(),
        "slug": slug,
        "section": body.section,
        "difficulty": body.difficulty,
        "description": body.description.strip(),
        "estimated_minutes": body.estimated_minutes,
        "is_published": body.is_published,
        "is_archived": False,
        "introduction": body.introduction.strip() or body.description.strip(),
        "concepts": [c.model_dump() for c in body.concepts],
        "formulas_and_shortcuts": [f.model_dump() for f in body.formulas_and_shortcuts],
        "solved_examples": [e.model_dump() for e in body.solved_examples],
        "practice_questions": [p.model_dump() for p in body.practice_questions],
        "author_id": to_object_id(current_user["id"], "user_id"),
        "order": await db.modules.count_documents({"section": body.section}) + 1,
        "created_at": now,
        "updated_at": now,
    }
    res = await db.modules.insert_one(mod_doc)
    mod_doc["_id"] = res.inserted_id
    return success_response({"module": serialize_doc(mod_doc)})


@router.patch("/{module_id}")
async def update_module(
    module_id: str,
    body: ModuleUpdateRequest,
    current_user=Depends(require_roles("faculty", "admin")),
):
    db = get_db()
    oid = to_object_id(module_id, "module_id")
    existing = await db.modules.find_one({"_id": oid})
    if not existing:
        raise AppError("MODULE_NOT_FOUND", "Learning module not found.", status_code=404)

    updates = {k: v for k, v in body.model_dump(exclude_none=True).items()}
    for list_key in ("concepts", "formulas_and_shortcuts", "solved_examples", "practice_questions"):
        if list_key in updates:
            updates[list_key] = [
                item.model_dump() if hasattr(item, "model_dump") else item for item in updates[list_key]
            ]
    updates["updated_at"] = datetime.now(timezone.utc)

    await db.modules.update_one({"_id": oid}, {"$set": updates})
    updated = await db.modules.find_one({"_id": oid})
    return success_response({"module": serialize_doc(updated)})


@router.post("/{module_id}/progress")
async def update_module_progress(
    module_id: str,
    body: ModuleProgressUpdateRequest,
    current_user=Depends(require_roles("student")),
):
    db = get_db()
    mod_oid = to_object_id(module_id, "module_id")
    user_oid = to_object_id(current_user["id"], "user_id")

    mod = await db.modules.find_one({"_id": mod_oid, "is_published": True, "is_archived": {"$ne": True}})
    if not mod:
        raise AppError("MODULE_NOT_FOUND", "Learning module not found.", status_code=404)

    existing = await db.module_progress.find_one({"user_id": user_oid, "module_id": mod_oid})
    merged_concepts = sorted(
        set(existing.get("completed_concepts", []) if existing else []) | set(body.completed_concepts)
    )
    viewed_intro = bool((existing and existing.get("viewed_intro")) or body.viewed_intro)
    viewed_formulas = bool((existing and existing.get("viewed_formulas")) or body.viewed_formulas)
    viewed_examples = bool((existing and existing.get("viewed_examples")) or body.viewed_examples)
    hw_done = bool(existing and existing.get("homework_completed"))

    temp_prog = {
        "completed_concepts": merged_concepts,
        "viewed_intro": viewed_intro,
        "viewed_formulas": viewed_formulas,
        "viewed_examples": viewed_examples,
        "practice_completed": bool(existing and existing.get("practice_completed")),
    }
    pct, is_done = _compute_completion_percent(mod, temp_prog, hw_done)
    now = datetime.now(timezone.utc)

    await db.module_progress.update_one(
        {"user_id": user_oid, "module_id": mod_oid},
        {
            "$set": {
                "completed_concepts": merged_concepts,
                "viewed_intro": viewed_intro,
                "viewed_formulas": viewed_formulas,
                "viewed_examples": viewed_examples,
                "completion_percent": pct,
                "is_completed": is_done,
                "updated_at": now,
            },
            "$setOnInsert": {
                "practice_completed": False,
                "practice_accuracy": 0.0,
                "homework_completed": hw_done,
                "created_at": now,
            },
        },
        upsert=True,
    )

    if merged_concepts:
        await award_points(
            db,
            current_user["id"],
            event_key=f"module:{module_id}:study",
            points=15,
            reason=f"Studied concepts in {mod['title']}",
            category="modules",
        )
    if is_done:
        await award_points(
            db,
            current_user["id"],
            event_key=f"module:{module_id}:complete",
            points=25,
            reason=f"Completed module: {mod['title']}",
            category="modules",
        )

    saved = await db.module_progress.find_one({"user_id": user_oid, "module_id": mod_oid})
    return success_response({"progress": serialize_doc(saved)})


@router.post("/{module_id}/practice")
async def submit_practice(
    module_id: str,
    body: PracticeSubmitRequest,
    current_user=Depends(require_roles("student")),
):
    db = get_db()
    mod_oid = to_object_id(module_id, "module_id")
    user_oid = to_object_id(current_user["id"], "user_id")

    mod = await db.modules.find_one({"_id": mod_oid, "is_published": True, "is_archived": {"$ne": True}})
    if not mod:
        raise AppError("MODULE_NOT_FOUND", "Learning module not found.", status_code=404)

    questions = mod.get("practice_questions", [])
    if not questions:
        raise AppError("NO_PRACTICE_QUESTIONS", "This module has no practice questions yet.", status_code=400)

    correct_count = 0
    feedback = []
    for q in questions:
        qid = q["id"]
        selected = body.answers.get(qid)
        is_correct = selected is not None and int(selected) == int(q["correct_index"])
        if is_correct:
            correct_count += 1
        feedback.append(
            {
                "question_id": qid,
                "question": q["question"],
                "options": q["options"],
                "selected_index": selected,
                "correct_index": q["correct_index"],
                "is_correct": is_correct,
                "explanation": q["explanation"],
            }
        )

    accuracy = round((correct_count / len(questions)) * 100.0, 1)
    now = datetime.now(timezone.utc)
    attempt_doc = {
        "user_id": user_oid,
        "module_id": mod_oid,
        "module_title": mod["title"],
        "section": mod.get("section", ""),
        "answers": body.answers,
        "correct_count": correct_count,
        "total_questions": len(questions),
        "accuracy_percent": accuracy,
        "created_at": now,
    }
    res = await db.practice_attempts.insert_one(attempt_doc)
    attempt_doc["_id"] = res.inserted_id

    existing = await db.module_progress.find_one({"user_id": user_oid, "module_id": mod_oid})
    best_acc = max(accuracy, float(existing.get("practice_accuracy", 0.0)) if existing else 0.0)
    hw_done = bool(existing and existing.get("homework_completed"))
    temp_prog = {
        "completed_concepts": existing.get("completed_concepts", []) if existing else [],
        "viewed_intro": bool(existing and existing.get("viewed_intro")),
        "viewed_formulas": bool(existing and existing.get("viewed_formulas")),
        "viewed_examples": bool(existing and existing.get("viewed_examples")),
        "practice_completed": True,
    }
    pct, is_done = _compute_completion_percent(mod, temp_prog, hw_done)

    await db.module_progress.update_one(
        {"user_id": user_oid, "module_id": mod_oid},
        {
            "$set": {
                "practice_completed": True,
                "practice_accuracy": best_acc,
                "completion_percent": pct,
                "is_completed": is_done,
                "updated_at": now,
            },
            "$setOnInsert": {
                "completed_concepts": [],
                "viewed_intro": True,
                "viewed_formulas": False,
                "viewed_examples": False,
                "homework_completed": hw_done,
                "created_at": now,
            },
        },
        upsert=True,
    )

    await award_points(
        db,
        current_user["id"],
        event_key=f"practice:{module_id}:complete",
        points=20,
        reason=f"Completed practice MCQs in {mod['title']}",
        category="practice",
    )

    return success_response(
        {
            "attempt": serialize_doc(attempt_doc),
            "feedback": feedback,
            "module_completion_percent": pct,
        }
    )
