from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, Query

from app.core.database import get_db
from app.core.deps import require_roles
from app.core.errors import AppError
from app.core.security import hash_password
from app.schemas.admin import (
    AssignmentRequest,
    CreateFacultyRequest,
    PlatformSettingsRequest,
    UserStatusRequest,
)
from app.services.scoring import SECTION_ORDER, get_platform_settings
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_doc, serialize_list, success_response

router = APIRouter(prefix="/admin", tags=["Platform Administration"])


@router.get("/analytics")
async def platform_analytics(current_user=Depends(require_roles("admin"))):
    db = get_db()
    total_users = await db.users.count_documents({})
    students_count = await db.users.count_documents({"role": "student"})
    faculty_count = await db.users.count_documents({"role": "faculty"})
    admins_count = await db.users.count_documents({"role": "admin"})
    modules_count = await db.modules.count_documents({"is_archived": {"$ne": True}})
    assessments_taken = await db.assessment_attempts.count_documents({})
    practice_attempts = await db.practice_attempts.count_documents({})
    homework_submitted = await db.homework_submissions.count_documents({})

    # Section-wise question bank & assessment performance
    section_performance = []
    for sec in SECTION_ORDER + ["Combined"]:
        atts = await db.assessment_attempts.find({"category": sec}).to_list(length=500)
        avg_acc = round(sum(float(a.get("accuracy_percent", 0)) for a in atts) / len(atts), 1) if atts else 0.0
        q_count = (
            await db.question_bank.count_documents({"is_active": True})
            if sec == "Combined"
            else await db.question_bank.count_documents({"section": sec, "is_active": True})
        )
        mod_count = (
            modules_count
            if sec == "Combined"
            else await db.modules.count_documents({"section": sec, "is_archived": {"$ne": True}})
        )
        section_performance.append(
            {
                "section": sec,
                "modules_count": mod_count,
                "question_bank_count": q_count,
                "attempts_count": len(atts),
                "average_accuracy": avg_acc,
            }
        )

    faculty_actions = await db.homework_assignments.count_documents({}) + await db.question_bank.count_documents(
        {"created_by": {"$exists": True}}
    )

    return success_response(
        {
            "users": {
                "total": total_users,
                "students": students_count,
                "faculty": faculty_count,
                "admins": admins_count,
            },
            "engagement": {
                "modules_count": modules_count,
                "assessments_taken": assessments_taken,
                "practice_attempts": practice_attempts,
                "homework_submitted": homework_submitted,
                "faculty_actions": faculty_actions,
            },
            "section_performance": section_performance,
        }
    )


@router.get("/users")
async def list_users(
    role: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    current_user=Depends(require_roles("admin")),
):
    db = get_db()
    query = {}
    if role:
        query["role"] = role
    users = await db.users.find(query).sort("created_at", -1).to_list(length=300)
    if search:
        s = search.strip().lower()
        users = [
            u
            for u in users
            if s in u.get("full_name", "").lower()
            or s in u.get("email", "").lower()
            or s in str(u.get("usn", "")).lower()
        ]
    return success_response({"users": serialize_list(users, exclude=["password_hash"])})


@router.post("/faculty", status_code=201)
async def create_faculty(
    body: CreateFacultyRequest,
    current_user=Depends(require_roles("admin")),
):
    db = get_db()
    email = body.email.strip().lower()
    if await db.users.find_one({"email": email}):
        raise AppError("EMAIL_EXISTS", "An account with this email already exists.", status_code=409)

    now = datetime.now(timezone.utc)
    doc = {
        "full_name": body.full_name.strip(),
        "email": email,
        "password_hash": await hash_password(body.password),
        "role": "faculty",
        "department": body.department.strip(),
        "is_active": True,
        "created_at": now,
        "updated_at": now,
    }
    res = await db.users.insert_one(doc)
    doc["_id"] = res.inserted_id

    await db.audit_logs.insert_one(
        {
            "actor_id": to_object_id(current_user["id"], "user_id"),
            "actor_email": current_user["email"],
            "action": "FACULTY_PROVISIONED",
            "target": email,
            "details": f"Provisioned faculty member {body.full_name}",
            "created_at": now,
        }
    )

    return success_response({"user": serialize_doc(doc, exclude=["password_hash"])})


@router.patch("/users/{user_id}/status")
async def toggle_user_status(
    user_id: str,
    body: UserStatusRequest,
    current_user=Depends(require_roles("admin")),
):
    db = get_db()
    oid = to_object_id(user_id, "user_id")
    target = await db.users.find_one({"_id": oid})
    if not target:
        raise AppError("USER_NOT_FOUND", "User not found.", status_code=404)
    if str(oid) == current_user["id"] and not body.is_active:
        raise AppError("CANNOT_DISABLE_SELF", "You cannot deactivate your own admin account.", status_code=400)

    now = datetime.now(timezone.utc)
    await db.users.update_one({"_id": oid}, {"$set": {"is_active": body.is_active, "updated_at": now}})
    await db.audit_logs.insert_one(
        {
            "actor_id": to_object_id(current_user["id"], "user_id"),
            "actor_email": current_user["email"],
            "action": "USER_STATUS_UPDATED",
            "target": target["email"],
            "details": f"Set is_active={body.is_active}",
            "created_at": now,
        }
    )
    updated = await db.users.find_one({"_id": oid})
    return success_response({"user": serialize_doc(updated, exclude=["password_hash"])})


@router.get("/assignments")
async def list_assignments(current_user=Depends(require_roles("admin"))):
    db = get_db()
    rows = await db.faculty_assignments.find({}).to_list(length=300)
    enriched = []
    for r in rows:
        st = await db.users.find_one({"_id": r["student_id"]})
        fac = await db.users.find_one({"_id": r["faculty_id"]})
        doc = serialize_doc(r)
        doc["student_name"] = st.get("full_name", "—") if st else "—"
        doc["student_usn"] = st.get("usn", "—") if st else "—"
        doc["faculty_name"] = fac.get("full_name", "—") if fac else "—"
        doc["faculty_email"] = fac.get("email", "—") if fac else "—"
        enriched.append(doc)
    return success_response({"assignments": enriched})


@router.post("/assignments", status_code=201)
async def assign_student_to_faculty(
    body: AssignmentRequest,
    current_user=Depends(require_roles("admin")),
):
    db = get_db()
    st_oid = to_object_id(body.student_id, "student_id")
    fac_oid = to_object_id(body.faculty_id, "faculty_id")

    student = await db.users.find_one({"_id": st_oid, "role": "student"})
    if not student:
        raise AppError("STUDENT_NOT_FOUND", "Student account not found.", status_code=404)
    faculty = await db.users.find_one({"_id": fac_oid, "role": "faculty"})
    if not faculty:
        raise AppError("FACULTY_NOT_FOUND", "Faculty account not found.", status_code=404)

    now = datetime.now(timezone.utc)
    await db.faculty_assignments.update_one(
        {"student_id": st_oid},
        {
            "$set": {
                "student_id": st_oid,
                "faculty_id": fac_oid,
                "assigned_by": to_object_id(current_user["id"], "user_id"),
                "updated_at": now,
            },
            "$setOnInsert": {"created_at": now},
        },
        upsert=True,
    )
    await db.audit_logs.insert_one(
        {
            "actor_id": to_object_id(current_user["id"], "user_id"),
            "actor_email": current_user["email"],
            "action": "FACULTY_ASSIGNMENT",
            "target": student["email"],
            "details": f"Assigned {student['full_name']} to {faculty['full_name']}",
            "created_at": now,
        }
    )
    doc = await db.faculty_assignments.find_one({"student_id": st_oid})
    return success_response({"assignment": serialize_doc(doc)})


@router.get("/audit-logs")
async def list_audit_logs(current_user=Depends(require_roles("admin"))):
    db = get_db()
    logs = await db.audit_logs.find({}).sort("created_at", -1).to_list(length=150)
    return success_response({"logs": serialize_list(logs)})


@router.get("/settings")
async def get_settings(current_user=Depends(require_roles("admin"))):
    db = get_db()
    data = await get_platform_settings(db)
    return success_response({"settings": data})


@router.put("/settings")
async def update_settings(
    body: PlatformSettingsRequest,
    current_user=Depends(require_roles("admin")),
):
    total = round(body.assessment_weight + body.activities_weight + body.modules_weight, 4)
    if abs(total - 1.0) > 0.01:
        raise AppError(
            "INVALID_WEIGHTS",
            f"Scoring weights must sum to 1.0 (currently {total}).",
            status_code=400,
        )

    db = get_db()
    now = datetime.now(timezone.utc)
    await db.platform_settings.update_one(
        {"_id": "global"},
        {
            "$set": {
                "assessment_weight": body.assessment_weight,
                "activities_weight": body.activities_weight,
                "modules_weight": body.modules_weight,
                "passing_readiness_threshold": body.passing_readiness_threshold,
                "updated_at": now,
            }
        },
        upsert=True,
    )
    await db.audit_logs.insert_one(
        {
            "actor_id": to_object_id(current_user["id"], "user_id"),
            "actor_email": current_user["email"],
            "action": "SETTINGS_UPDATED",
            "target": "platform_settings",
            "details": f"Weights: A={body.assessment_weight}, HW={body.activities_weight}, M={body.modules_weight}",
            "created_at": now,
        }
    )
    return success_response({"settings": body.model_dump()})
