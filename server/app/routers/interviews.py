from datetime import datetime, timezone
from fastapi import APIRouter, Depends

from app.core.database import get_db
from app.core.deps import require_roles
from app.core.errors import AppError
from app.schemas.interviews import InterviewSubmitRequest
from app.services.gamification import award_points
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_doc, serialize_list, success_response

router = APIRouter(prefix="/interviews", tags=["Mock Interview Lab"])


@router.get("/questions")
async def list_interview_questions(
    category: str = None,
    current_user=Depends(require_roles("student", "faculty", "admin")),
):
    db = get_db()
    query = {"is_active": True}
    if category:
        query["category"] = category
    questions = await db.interview_questions.find(query).to_list(length=100)
    return success_response({"questions": serialize_list(questions)})


@router.post("/submissions", status_code=201)
async def submit_interview_practice(
    body: InterviewSubmitRequest,
    current_user=Depends(require_roles("student")),
):
    db = get_db()
    q_oid = to_object_id(body.question_id, "question_id")
    question = await db.interview_questions.find_one({"_id": q_oid, "is_active": True})
    if not question:
        raise AppError("QUESTION_NOT_FOUND", "Interview question not found.", status_code=404)

    now = datetime.now(timezone.utc)
    checklist_total = max(1, len(body.self_checklist))
    checklist_yes = sum(1 for v in body.self_checklist.values() if v)
    self_score = round((checklist_yes / checklist_total) * 100.0, 1) if body.self_checklist else 80.0

    doc = {
        "user_id": to_object_id(current_user["id"], "user_id"),
        "question_id": q_oid,
        "question_prompt": question["prompt"],
        "category": question["category"],
        "situation": body.situation.strip(),
        "task": body.task.strip(),
        "action": body.action.strip(),
        "result": body.result.strip(),
        "self_checklist": body.self_checklist,
        "self_score": self_score,
        "confidence_rating": body.confidence_rating,
        "created_at": now,
    }
    res = await db.interview_submissions.insert_one(doc)
    doc["_id"] = res.inserted_id

    awarded = await award_points(
        db,
        current_user["id"],
        event_key=f"interview:{body.question_id}",
        points=20,
        reason=f"Practiced STAR interview: {question['category']}",
        category="interviews",
    )

    return success_response(
        {
            "submission": serialize_doc(doc),
            "points_awarded": 20 if awarded else 0,
        }
    )


@router.get("/history")
async def interview_history(current_user=Depends(require_roles("student"))):
    db = get_db()
    docs = (
        await db.interview_submissions.find({"user_id": to_object_id(current_user["id"], "user_id")})
        .sort("created_at", -1)
        .to_list(length=50)
    )
    return success_response({"submissions": serialize_list(docs)})
