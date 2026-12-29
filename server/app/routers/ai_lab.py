from datetime import datetime, timezone
import os
import random
from typing import Any, Dict, List, Optional
import uuid
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.deps import require_roles
from app.services.gamification import award_points
from app.services.scoring import compute_student_metrics
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_doc, serialize_list, success_response

router = APIRouter(prefix="/ai-lab", tags=["AI Tutor & Skills Lab"])


class AIPracticeGenerateRequest(BaseModel):
    section: str = Field(default="Quantitative Aptitude")
    topic: Optional[str] = None
    difficulty: Optional[str] = Field(default=None, pattern="^(Easy|Intermediate|Advanced)$")
    count: int = Field(default=20, ge=5, le=20)


class AIPracticeSubmitRequest(BaseModel):
    session_id: str
    section: str
    topic: Optional[str] = None
    difficulty: str
    questions: List[Dict[str, Any]]
    answers: Dict[str, int]
    time_taken_seconds: int = 0


class DailyChallengeSubmitRequest(BaseModel):
    answers: Dict[str, int]


class AIChatRequest(BaseModel):
    message: str = Field(..., min_length=2, max_length=1500)
    topic: Optional[str] = None


def _shuffle_options(options: List[str], correct_index: int) -> tuple[List[str], int]:
    lower_opts = [o.lower() for o in options]
    if any(tok in o for o in lower_opts for tok in ("none of these", "all of the above", "both a and b")):
        return list(options), correct_index
    indexed = list(enumerate(options))
    random.shuffle(indexed)
    new_opts = [t for _, t in indexed]
    new_correct = next(i for i, (orig, _) in enumerate(indexed) if orig == correct_index)
    return new_opts, new_correct


def _generate_parametric_variants(section: str, topic: Optional[str], difficulty: str, needed: int) -> List[Dict[str, Any]]:
    """Generate mathematically verified parametric variations so 20-question sets never repeat identical numbers."""
    variants: List[Dict[str, Any]] = []
    t_label = topic or section

    if section == "Quantitative Aptitude":
        templates = [
            # Percentage discount variation
            lambda idx: (
                lambda price, disc: {
                    "id": f"var-qa-{uuid.uuid4().hex[:8]}",
                    "section": "Quantitative Aptitude",
                    "module_name": t_label,
                    "difficulty": difficulty,
                    "question_text": f"A product costs ₹{price} and is offered at a {disc}% discount. What is the final selling price?",
                    "options": [
                        f"₹{int(price * (100 - disc) / 100)}",
                        f"₹{int(price * (100 - disc) / 100) + 25}",
                        f"₹{int(price * (100 - disc) / 100) - 20}",
                        f"₹{int(price * (100 - disc) / 100) + 50}",
                    ],
                    "correct_index": 0,
                    "explanation": f"Discount = {disc}% of ₹{price} = ₹{int(price * disc / 100)}. Selling price = ₹{price} - ₹{int(price * disc / 100)} = ₹{int(price * (100 - disc) / 100)}.",
                    "hint": f"Compute {disc}% of {price} and subtract it from {price}.",
                    "is_variant": True,
                }
            )(random.choice([400, 500, 600, 800, 1000, 1200, 1500, 2000]), random.choice([10, 15, 20, 25, 30])),
            # Simple Interest variation
            lambda idx: (
                lambda p, r, t: {
                    "id": f"var-si-{uuid.uuid4().hex[:8]}",
                    "section": "Quantitative Aptitude",
                    "module_name": t_label,
                    "difficulty": difficulty,
                    "question_text": f"Calculate the simple interest on ₹{p} at {r}% per annum for {t} years.",
                    "options": [
                        f"₹{int(p * r * t / 100) + 40}",
                        f"₹{int(p * r * t / 100)}",
                        f"₹{int(p * r * t / 100) - 30}",
                        f"₹{int(p * r * t / 100) + 80}",
                    ],
                    "correct_index": 1,
                    "explanation": f"SI = (P × R × T) / 100 = ({p} × {r} × {t}) / 100 = ₹{int(p * r * t / 100)}.",
                    "hint": "Use SI = (Principal × Rate × Time) / 100.",
                    "is_variant": True,
                }
            )(random.choice([1000, 2000, 2500, 3000, 4000, 5000]), random.choice([4, 5, 6, 8, 10]), random.choice([2, 3, 4])),
            # Speed-Time-Distance variation
            lambda idx: (
                lambda spd, hrs: {
                    "id": f"var-std-{uuid.uuid4().hex[:8]}",
                    "section": "Quantitative Aptitude",
                    "module_name": t_label,
                    "difficulty": difficulty,
                    "question_text": f"A bus travels steadily at {spd} km/h. What distance does it cover in {hrs} hours?",
                    "options": [
                        f"{spd * hrs} km",
                        f"{spd * hrs + 20} km",
                        f"{spd * hrs - 15} km",
                        f"{spd * hrs + 35} km",
                    ],
                    "correct_index": 0,
                    "explanation": f"Distance = Speed × Time = {spd} × {hrs} = {spd * hrs} km.",
                    "hint": "Multiply speed by time.",
                    "is_variant": True,
                }
            )(random.choice([40, 45, 50, 55, 60, 65, 75]), random.choice([2, 3, 4, 5])),
        ]
        for i in range(needed):
            item = templates[i % len(templates)](i)
            opts, cidx = _shuffle_options(item["options"], item["correct_index"])
            item["options"] = opts
            item["correct_index"] = cidx
            variants.append(item)
    elif section == "Logical Reasoning":
        for i in range(needed):
            start = random.randint(2, 18)
            step = random.randint(3, 9)
            seq = [start + step * k for k in range(5)]
            ans = start + step * 5
            opts, cidx = _shuffle_options([str(ans), str(ans + 2), str(ans - 3), str(ans + step)], 0)
            variants.append(
                {
                    "id": f"var-lr-{uuid.uuid4().hex[:8]}",
                    "section": "Logical Reasoning",
                    "module_name": t_label,
                    "difficulty": difficulty,
                    "question_text": f"Find the next number in the sequence: {', '.join(map(str, seq))}, ?",
                    "options": opts,
                    "correct_index": cidx,
                    "explanation": f"Each term increases by +{step}. Therefore {seq[-1]} + {step} = {ans}.",
                    "hint": "Subtract adjacent numbers to find the constant step.",
                    "is_variant": True,
                }
            )
    return variants


async def _determine_adaptive_difficulty(db, user_oid, section: str, topic: Optional[str]) -> tuple[str, float, str]:
    """Analyze actual DB performance to scale difficulty: <50% Easy, 50-80% Intermediate, >80% Advanced."""
    attempts = await db.assessment_attempts.find({"user_id": user_oid}).sort("created_at", -1).to_list(length=30)
    practice = await db.practice_attempts.find({"user_id": user_oid}).sort("created_at", -1).to_list(length=30)

    scores: List[float] = []
    if topic:
        t_low = topic.strip().lower()
        for a in attempts:
            for k, st in a.get("topic_breakdown", {}).items():
                if t_low in k.lower() and st.get("total", 0) > 0:
                    scores.append((st["correct"] / st["total"]) * 100.0)
        for p in practice:
            if t_low in p.get("module_title", "").lower():
                scores.append(float(p.get("accuracy_percent", 0)))
    if not scores:
        for a in attempts:
            if a.get("category") in (section, "Combined"):
                scores.append(float(a.get("accuracy_percent", 0)))
        for p in practice:
            if p.get("section") == section:
                scores.append(float(p.get("accuracy_percent", 0)))

    if not scores:
        return "Easy", 0.0, "Starting at foundational level because no prior attempts were recorded yet."

    avg = round(sum(scores) / len(scores), 1)
    if avg < 50.0:
        return "Easy", avg, f"Accuracy is {avg}% (<50%), so AI Tutor lowered difficulty to rebuild core fundamentals."
    if avg <= 80.0:
        return "Intermediate", avg, f"Accuracy is {avg}% (50%–80%), so AI Tutor maintained Intermediate difficulty with targeted variations."
    return "Advanced", avg, f"Accuracy is {avg}% (>80%), so AI Tutor scaled up to Advanced real-world problems."


@router.get("/roadmap")
async def get_ai_roadmap(current_user=Depends(require_roles("student"))):
    db = get_db()
    user_oid = to_object_id(current_user["id"], "user_id")
    metrics = await compute_student_metrics(db, current_user["id"])

    modules = await db.modules.find({"is_published": True, "is_archived": {"$ne": True}}).sort("order", 1).to_list(length=100)
    progress_docs = await db.module_progress.find({"user_id": user_oid}).to_list(length=100)
    prog_map = {str(p["module_id"]): p for p in progress_docs}

    attempts = await db.assessment_attempts.find({"user_id": user_oid}).sort("created_at", -1).to_list(length=50)
    practice_attempts = await db.practice_attempts.find({"user_id": user_oid}).sort("created_at", -1).to_list(length=100)

    topic_scores: Dict[str, List[float]] = {}
    for att in attempts:
        for topic, stats in att.get("topic_breakdown", {}).items():
            if stats.get("total", 0) > 0:
                topic_scores.setdefault(topic, []).append(round((stats["correct"] / stats["total"]) * 100.0, 1))
    for pa in practice_attempts:
        mtitle = pa.get("module_title")
        if mtitle:
            topic_scores.setdefault(mtitle, []).append(float(pa.get("accuracy_percent", 0)))

    topic_avg = {t: round(sum(vals) / len(vals), 1) for t, vals in topic_scores.items()}
    weak_areas = sorted([t for t, v in topic_avg.items() if v < 70.0], key=lambda t: topic_avg[t])
    strong_areas = sorted([t for t, v in topic_avg.items() if v >= 70.0], key=lambda t: -topic_avg[t])
    sec_score_map = {s["section"]: s["assessment_score"] for s in metrics.get("section_stats", [])}

    milestones = []
    priority_num = 1
    seen_mod_ids = set()

    for mod in modules:
        mid = str(mod["_id"])
        prog = prog_map.get(mid, {})
        if prog.get("is_completed"):
            continue
        title = mod["title"]
        sec = mod["section"]
        t_score = topic_avg.get(title)
        s_score = sec_score_map.get(sec, 0)
        if title in weak_areas or (len(attempts) > 0 and s_score < 70.0):
            reason = (
                f"Recommended because your {title} accuracy is {t_score}%, below the 70% mastery threshold."
                if t_score is not None
                else f"Recommended because your {sec} assessment score is {s_score}%, below the 70% threshold."
            )
            milestones.append(
                {
                    "priority": priority_num,
                    "priority_level": "High Priority",
                    "module_id": mid,
                    "topic_name": title,
                    "section": sec,
                    "reason": reason,
                    "estimated_minutes": mod.get("estimated_minutes", 45),
                    "lessons_count": len(mod.get("concepts", [])) or 3,
                    "skill_points": 40,
                    "completion_percent": prog.get("completion_percent", 0),
                }
            )
            seen_mod_ids.add(mid)
            priority_num += 1
            if len(milestones) >= 4:
                break

    for mod in modules:
        mid = str(mod["_id"])
        if mid in seen_mod_ids or prog_map.get(mid, {}).get("is_completed"):
            continue
        sec = mod["section"]
        milestones.append(
            {
                "priority": priority_num,
                "priority_level": "Medium Priority" if priority_num <= 6 else "Low Priority",
                "module_id": mid,
                "topic_name": mod["title"],
                "section": sec,
                "reason": (
                    f"Next foundational step in {sec} to strengthen your placement readiness."
                    if not attempts
                    else f"Recommended progression in {sec} to advance to higher difficulty."
                ),
                "estimated_minutes": mod.get("estimated_minutes", 45),
                "lessons_count": len(mod.get("concepts", [])) or 3,
                "skill_points": 30,
                "completion_percent": prog_map.get(mid, {}).get("completion_percent", 0),
            }
        )
        seen_mod_ids.add(mid)
        priority_num += 1
        if len(milestones) >= 8:
            break

    return success_response(
        {
            "has_assessment_data": len(attempts) > 0,
            "overall_skill_score": metrics.get("assessment_score", 0),
            "weak_areas": weak_areas,
            "strong_areas": strong_areas,
            "section_stats": metrics.get("section_stats", []),
            "milestones": milestones,
            "ai_configured": bool(os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")),
        }
    )


@router.post("/practice/generate")
async def generate_ai_practice(
    body: AIPracticeGenerateRequest,
    current_user=Depends(require_roles("student")),
):
    db = get_db()
    user_oid = to_object_id(current_user["id"], "user_id")
    adaptive_diff, prior_acc, adaptive_reason = await _determine_adaptive_difficulty(
        db, user_oid, body.section, body.topic
    )
    chosen_diff = body.difficulty or adaptive_diff

    query: Dict[str, Any] = {"section": body.section, "is_active": True}
    pool = await db.question_bank.find(query).to_list(length=300)
    if body.topic:
        t_low = body.topic.strip().lower()
        topic_matches = [q for q in pool if t_low in q.get("module_name", "").lower()]
        if topic_matches:
            pool = topic_matches

    # Prioritize chosen difficulty first, then fill from remaining pool
    primary = [q for q in pool if q.get("difficulty") == chosen_diff]
    secondary = [q for q in pool if q.get("difficulty") != chosen_diff]
    random.shuffle(primary)
    random.shuffle(secondary)
    combined_pool = primary + secondary

    questions: List[Dict[str, Any]] = []
    seen_texts = set()
    for q in combined_pool:
        qtxt = q["question_text"].strip()
        if qtxt in seen_texts:
            continue
        seen_texts.add(qtxt)
        opts, cidx = _shuffle_options(q["options"], int(q["correct_index"]))
        questions.append(
            {
                "id": str(q["_id"]),
                "section": q["section"],
                "module_name": q["module_name"],
                "difficulty": q.get("difficulty", chosen_diff),
                "question_text": qtxt,
                "options": opts,
                "correct_index": cidx,
                "explanation": q["explanation"],
                "hint": f"Review the core rule in '{q['module_name']}' before selecting.",
                "is_variant": False,
            }
        )
        if len(questions) >= body.count:
            break

    # Top up to exact requested count (default 20) using verified parametric variants
    if len(questions) < body.count:
        extra = _generate_parametric_variants(body.section, body.topic, chosen_diff, body.count - len(questions))
        questions.extend(extra)

    random.shuffle(questions)
    questions = questions[: body.count]
    session_id = uuid.uuid4().hex

    return success_response(
        {
            "session_id": session_id,
            "adaptive_difficulty": chosen_diff,
            "prior_accuracy": prior_acc,
            "adaptive_reason": adaptive_reason,
            "questions": questions,
        }
    )


@router.post("/practice/submit", status_code=201)
async def submit_ai_practice(
    body: AIPracticeSubmitRequest,
    current_user=Depends(require_roles("student")),
):
    db = get_db()
    user_oid = to_object_id(current_user["id"], "user_id")
    now = datetime.now(timezone.utc)

    total = len(body.questions)
    correct = 0
    weak_topics: Dict[str, int] = {}
    feedback = []

    for q in body.questions:
        qid = q["id"]
        sel = body.answers.get(qid)
        cidx = int(q["correct_index"])
        is_ok = sel is not None and int(sel) == cidx
        if is_ok:
            correct += 1
        else:
            mod_name = q.get("module_name", body.section)
            weak_topics[mod_name] = weak_topics.get(mod_name, 0) + 1
            # Save to Mistake Notebook
            await db.mistake_notebook.update_one(
                {"user_id": user_oid, "question_text": q["question_text"]},
                {
                    "$set": {
                        "user_id": user_oid,
                        "section": q.get("section", body.section),
                        "topic": mod_name,
                        "question_text": q["question_text"],
                        "options": q["options"],
                        "selected_index": sel,
                        "correct_index": cidx,
                        "explanation": q.get("explanation", ""),
                        "attempted_at": now,
                    }
                },
                upsert=True,
            )

        feedback.append(
            {
                "question_id": qid,
                "question_text": q["question_text"],
                "options": q["options"],
                "selected_index": sel,
                "correct_index": cidx,
                "is_correct": is_ok,
                "explanation": q.get("explanation", ""),
                "topic": q.get("module_name", body.section),
            }
        )

    accuracy = round((correct / total) * 100.0, 1) if total else 0.0
    await db.practice_attempts.insert_one(
        {
            "user_id": user_oid,
            "module_id": None,
            "module_title": body.topic or body.section,
            "section": body.section,
            "difficulty": body.difficulty,
            "correct_count": correct,
            "total_questions": total,
            "accuracy_percent": accuracy,
            "time_taken_seconds": body.time_taken_seconds,
            "created_at": now,
        }
    )

    # Update topic mastery
    topic_key = body.topic or body.section
    await db.topic_mastery.update_one(
        {"user_id": user_oid, "topic": topic_key},
        {
            "$set": {
                "section": body.section,
                "latest_accuracy": accuracy,
                "recommended_difficulty": "Easy" if accuracy < 50 else "Intermediate" if accuracy <= 80 else "Advanced",
                "updated_at": now,
            }
        },
        upsert=True,
    )

    await award_points(
        db,
        current_user["id"],
        event_key=f"ai_practice:{body.session_id}",
        points=25,
        reason=f"Completed 20-Q AI Practice in {topic_key} ({accuracy}%)",
        category="ai_practice",
    )

    next_diff = "Easy" if accuracy < 50 else "Intermediate" if accuracy <= 80 else "Advanced"
    return success_response(
        {
            "correct_count": correct,
            "total_questions": total,
            "accuracy_percent": accuracy,
            "weak_topics": list(weak_topics.keys()),
            "recommended_next_difficulty": next_diff,
            "feedback": feedback,
        }
    )


@router.get("/mistakes")
async def get_mistake_notebook(current_user=Depends(require_roles("student"))):
    db = get_db()
    user_oid = to_object_id(current_user["id"], "user_id")
    docs = await db.mistake_notebook.find({"user_id": user_oid}).sort("attempted_at", -1).to_list(length=100)
    return success_response({"mistakes": serialize_list(docs)})


@router.get("/daily-challenge")
async def get_daily_challenge(current_user=Depends(require_roles("student"))):
    db = get_db()
    user_oid = to_object_id(current_user["id"], "user_id")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    existing = await db.daily_challenges.find_one({"user_id": user_oid, "date": today})
    if existing:
        return success_response({"date": today, "completed": True, "score": existing["score"], "total": existing["total"], "questions": []})

    # Deterministically pick 5 questions rotated by date
    pool = await db.question_bank.find({"is_active": True}).to_list(length=330)
    rng = random.Random(today)
    picked = rng.sample(pool, min(5, len(pool)))
    questions = [
        {
            "id": str(q["_id"]),
            "section": q["section"],
            "module_name": q["module_name"],
            "question_text": q["question_text"],
            "options": q["options"],
        }
        for q in picked
    ]
    return success_response({"date": today, "completed": False, "questions": questions})


@router.post("/daily-challenge")
async def submit_daily_challenge(
    body: DailyChallengeSubmitRequest,
    current_user=Depends(require_roles("student")),
):
    db = get_db()
    user_oid = to_object_id(current_user["id"], "user_id")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    q_oids = [to_object_id(qid, "question_id") for qid in body.answers.keys()]
    q_docs = await db.question_bank.find({"_id": {"$in": q_oids}}).to_list(length=10)
    q_map = {str(q["_id"]): q for q in q_docs}

    score = 0
    for qid, sel in body.answers.items():
        q = q_map.get(qid)
        if q and int(sel) == int(q["correct_index"]):
            score += 1

    await db.daily_challenges.update_one(
        {"user_id": user_oid, "date": today},
        {"$set": {"score": score, "total": len(body.answers), "completed_at": datetime.now(timezone.utc)}},
        upsert=True,
    )
    await award_points(
        db,
        current_user["id"],
        event_key=f"daily_challenge:{today}",
        points=20,
        reason=f"Completed Daily Brain Challenge ({score}/{len(body.answers)})",
        category="daily_challenge",
    )
    return success_response({"score": score, "total": len(body.answers), "points_awarded": 20})


@router.post("/chat")
async def ai_chat(body: AIChatRequest, current_user=Depends(require_roles("student"))):
    db = get_db()
    msg = body.message.strip()
    msg_lower = msg.lower()
    ai_configured = bool(os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY"))

    modules = await db.modules.find({"is_published": True}).to_list(length=100)
    matched_mod = None
    if body.topic:
        t_low = body.topic.lower()
        matched_mod = next((m for m in modules if t_low in m["title"].lower()), None)
    if not matched_mod:
        matched_mod = next((m for m in modules if m["title"].lower() in msg_lower), None)
    if not matched_mod:
        for m in modules:
            words = [w for w in m["title"].lower().split() if len(w) > 3]
            if any(w in msg_lower for w in words):
                matched_mod = m
                break

    if matched_mod:
        formulas = matched_mod.get("formulas_and_shortcuts", [])
        examples = matched_mod.get("solved_examples", [])
        f_text = "\n".join(f"• {f['title']}: {f['formula']}" for f in formulas[:2])
        ex_text = ""
        if examples:
            ex = examples[0]
            ex_text = (
                f"\n\nStep-by-Step Example ({ex['question']}):\n"
                + "\n".join(f"{i+1}. {s}" for i, s in enumerate(ex.get("steps", [])))
                + f"\nAnswer: {ex['answer']}"
            )
        reply = (
            f"Topic Guide — {matched_mod['title']} ({matched_mod['section']}):\n\n"
            f"{matched_mod.get('introduction', matched_mod['description'])}\n\n"
            f"Key Formulas / Rules:\n{f_text}{ex_text}"
        )
    else:
        reply = (
            "I can help you with any module in Quantitative Aptitude, Logical Reasoning, or Verbal Ability! "
            "Mention a topic (for example: 'Explain Percentages', 'Explain Syllogisms', or 'Explain Subject-Verb Agreement') "
            "to get step-by-step concepts, formulas, and worked examples."
        )

    return success_response(
        {
            "reply": reply,
            "matched_module": serialize_doc(matched_mod, exclude=["practice_questions"]) if matched_mod else None,
            "external_llm_configured": ai_configured,
            "notice": (
                None
                if ai_configured
                else "External LLM API key is not configured; using SSDP curriculum-grounded study assistant."
            ),
        }
    )
