from datetime import datetime, timedelta, timezone
import logging
import re
import secrets
from typing import Optional
from fastapi import APIRouter, Depends, Query, Request
from fastapi.security import HTTPAuthorizationCredentials

from app.core.database import get_db
from app.core.deps import bearer_scheme, get_current_user
from app.core.errors import AppError
from app.core.rate_limit import limiter
from app.core.security import create_access_token, hash_password, verify_password
from app.schemas.auth import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    LoginRequest,
    NotificationPreferencesRequest,
    ProfileUpdateRequest,
    RegisterRequest,
    ResetPasswordRequest,
)
from app.utils.object_id import is_valid_object_id, to_object_id
from app.utils.serializers import serialize_doc, success_response

router = APIRouter(prefix="/auth", tags=["Authentication"])
logger = logging.getLogger("ssp.auth")


@router.get("/check-availability")
async def check_availability(
    username: Optional[str] = Query(default=None),
    usn: Optional[str] = Query(default=None),
    email: Optional[str] = Query(default=None),
):
    db = get_db()
    result = {}
    if username is not None:
        uname = username.strip().lower()
        exists = bool(uname) and await db.users.find_one({"username": uname}) is not None
        result["username_available"] = not exists
    if usn is not None:
        norm_usn = usn.strip().upper()
        exists = bool(norm_usn) and await db.users.find_one({"usn": norm_usn}) is not None
        result["usn_available"] = not exists
    if email is not None:
        norm_email = email.strip().lower()
        exists = bool(norm_email) and await db.users.find_one({"email": norm_email}) is not None
        result["email_available"] = not exists
    return success_response(result)


@router.post("/register", status_code=201)
@limiter.limit("20/minute")
async def register(request: Request, body: RegisterRequest):
    db = get_db()
    email = body.email.strip().lower()
    usn = body.usn.strip().upper()
    username = body.username.strip().lower() if body.username else None
    institute_name = re.sub(r"\s+", " ", body.institute_name.strip())

    if username and await db.users.find_one({"username": username}):
        raise AppError("USERNAME_EXISTS", "This username is already taken.", status_code=409)
    if await db.users.find_one({"email": email}):
        raise AppError("EMAIL_EXISTS", "An account with this email already exists.", status_code=409)
    if await db.users.find_one({"usn": usn}):
        raise AppError("USN_EXISTS", "An account with this USN already exists.", status_code=409)

    # Resolve or persist institute identifier
    inst_doc = None
    if body.institute_id and is_valid_object_id(body.institute_id):
        inst_doc = await db.institutes.find_one({"_id": to_object_id(body.institute_id, "institute_id")})
    if inst_doc is None:
        all_insts = await db.institutes.find({}).to_list(length=500)
        for cand in all_insts:
            if re.sub(r"\s+", " ", cand.get("name", "").strip()).lower() == institute_name.lower():
                inst_doc = cand
                break
    if inst_doc is None:
        now_inst = datetime.now(timezone.utc)
        tokens = re.findall(r"[a-zA-Z0-9]+", institute_name.upper())
        base_code = "".join(t[0] for t in tokens[:4]) or "INST"
        code = f"{base_code}-{len(all_insts) + 1}"
        while await db.institutes.find_one({"code": code}):
            code = f"{code}X"
        inst_doc = {
            "name": institute_name,
            "code": code,
            "city": "",
            "state": "",
            "is_custom": True,
            "created_at": now_inst,
        }
        ins = await db.institutes.insert_one(inst_doc)
        inst_doc["_id"] = ins.inserted_id

    now = datetime.now(timezone.utc)
    user_doc = {
        "full_name": body.full_name.strip(),
        "email": email,
        "password_hash": await hash_password(body.password),
        "role": "student",
        "usn": usn,
        "course": body.course.strip(),
        "branch": (body.branch or body.course).strip(),
        "semester": body.semester or 1,
        "institute_id": str(inst_doc["_id"]),
        "institute_code": inst_doc.get("code", ""),
        "institute_name": inst_doc["name"],
        "points": 0,
        "streak_days": 1,
        "is_active": True,
        "created_at": now,
        "updated_at": now,
    }
    if username:
        user_doc["username"] = username
    res = await db.users.insert_one(user_doc)
    user_doc["_id"] = res.inserted_id
    user_id = str(res.inserted_id)

    await db.audit_logs.insert_one(
        {
            "actor_id": res.inserted_id,
            "actor_email": email,
            "action": "USER_REGISTER",
            "target": email,
            "details": f"Registered student {usn} at {inst_doc['name']}",
            "created_at": now,
        }
    )

    token = create_access_token(subject=user_id, role="student")
    return success_response({"access_token": token, "token_type": "bearer", "user": serialize_doc(user_doc, exclude=["password_hash"])})


@router.post("/login")
@limiter.limit("30/minute")
async def login(request: Request, body: LoginRequest):
    db = get_db()
    email = body.email.strip().lower()
    user = await db.users.find_one({"email": email})
    if not user:
        raise AppError("INVALID_CREDENTIALS", "Incorrect email or password.", status_code=401)

    if user.get("role") == "faculty":
        raise AppError(
            "FACULTY_SIGNIN_DISABLED",
            "Faculty sign-in is currently rejected by platform authentication policy. Please contact an administrator.",
            status_code=403,
        )

    if not user.get("is_active", True):
        raise AppError("ACCOUNT_DISABLED", "This account has been deactivated.", status_code=403)

    valid = await verify_password(body.password, user.get("password_hash", ""))
    if not valid:
        raise AppError("INVALID_CREDENTIALS", "Incorrect email or password.", status_code=401)

    now = datetime.now(timezone.utc)
    await db.users.update_one({"_id": user["_id"]}, {"$set": {"last_login_at": now}})
    ua = request.headers.get("user-agent", "Browser Session")
    device_label = (
        "Edge on Windows" if "Edg" in ua
        else "Chrome on Android" if "Android" in ua
        else "Chrome on Windows" if "Chrome" in ua
        else "Web Browser"
    )
    client_ip = request.client.host if request.client else "127.0.0.1"
    await db.user_sessions.insert_one(
        {
            "user_id": user["_id"],
            "device": device_label,
            "location": "India",
            "ip_address": client_ip,
            "status": "Active Now",
            "created_at": now,
        }
    )
    await db.audit_logs.insert_one(
        {
            "actor_id": user["_id"],
            "actor_email": email,
            "action": "USER_LOGIN",
            "target": email,
            "details": f"Role {user['role']} authenticated",
            "created_at": now,
        }
    )

    token = create_access_token(subject=str(user["_id"]), role=user["role"])
    return success_response(
        {
            "access_token": token,
            "token_type": "bearer",
            "user": serialize_doc(user, exclude=["password_hash"]),
        }
    )


@router.post("/logout")
async def logout(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    current_user=Depends(get_current_user),
):
    db = get_db()
    if credentials and credentials.credentials:
        await db.revoked_tokens.update_one(
            {"token": credentials.credentials},
            {"$set": {"token": credentials.credentials, "user_id": current_user["id"], "revoked_at": datetime.now(timezone.utc)}},
            upsert=True,
        )
    return success_response({"message": "Logged out successfully."})


@router.post("/forgot-password")
@limiter.limit("10/minute")
async def forgot_password(request: Request, body: ForgotPasswordRequest):
    db = get_db()
    email = body.email.strip().lower()
    user = await db.users.find_one({"email": email})
    reset_token = None
    if user:
        reset_token = secrets.token_urlsafe(32)
        await db.password_resets.insert_one(
            {
                "user_id": user["_id"],
                "email": email,
                "token": reset_token,
                "used": False,
                "expires_at": datetime.now(timezone.utc) + timedelta(minutes=30),
                "created_at": datetime.now(timezone.utc),
            }
        )
        logger.info("Password reset token generated for %s: %s", email, reset_token)

    payload = {"message": "If an account exists for that email, a password reset link has been issued."}
    if reset_token:
        payload["dev_reset_token"] = reset_token
    return success_response(payload)


@router.post("/reset-password")
async def reset_password(body: ResetPasswordRequest):
    db = get_db()
    reset_doc = await db.password_resets.find_one({"token": body.token, "used": False})
    if not reset_doc:
        raise AppError("INVALID_RESET_TOKEN", "Invalid or already used reset token.", status_code=400)

    exp = reset_doc["expires_at"]
    if exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp < datetime.now(timezone.utc):
        raise AppError("EXPIRED_RESET_TOKEN", "Password reset token has expired.", status_code=400)

    new_hash = await hash_password(body.new_password)
    await db.users.update_one(
        {"_id": to_object_id(str(reset_doc["user_id"]), "user_id")},
        {"$set": {"password_hash": new_hash, "updated_at": datetime.now(timezone.utc)}},
    )
    await db.password_resets.update_one({"_id": reset_doc["_id"]}, {"$set": {"used": True}})
    return success_response({"message": "Password has been reset successfully."})


@router.get("/me")
async def me(current_user=Depends(get_current_user)):
    return success_response({"user": current_user})


@router.patch("/profile")
async def update_profile(body: ProfileUpdateRequest, current_user=Depends(get_current_user)):
    db = get_db()
    oid = to_object_id(current_user["id"], "user_id")
    updates = {k: v.strip() if isinstance(v, str) else v for k, v in body.model_dump(exclude_none=True).items()}
    if not updates:
        return success_response({"user": current_user})
    updates["updated_at"] = datetime.now(timezone.utc)
    await db.users.update_one({"_id": oid}, {"$set": updates})
    updated = await db.users.find_one({"_id": oid})
    return success_response({"user": serialize_doc(updated, exclude=["password_hash"])})


@router.post("/change-password")
async def change_password(body: ChangePasswordRequest, current_user=Depends(get_current_user)):
    db = get_db()
    oid = to_object_id(current_user["id"], "user_id")
    user = await db.users.find_one({"_id": oid})
    if not user:
        raise AppError("USER_NOT_FOUND", "User not found.", status_code=404)
    if not await verify_password(body.current_password, user.get("password_hash", "")):
        raise AppError("INVALID_PASSWORD", "Current password is incorrect.", status_code=400)
    new_hash = await hash_password(body.new_password)
    await db.users.update_one(
        {"_id": oid},
        {"$set": {"password_hash": new_hash, "updated_at": datetime.now(timezone.utc)}},
    )
    return success_response({"message": "Password changed successfully."})


@router.get("/preferences")
async def get_preferences(current_user=Depends(get_current_user)):
    db = get_db()
    user = await db.users.find_one({"_id": to_object_id(current_user["id"], "user_id")})
    prefs = (user or {}).get(
        "notification_preferences",
        {
            "weekly_assessment_reminders": True,
            "class_module_alerts": True,
            "streak_progress_notifications": True,
        },
    )
    return success_response({"preferences": prefs})


@router.put("/preferences")
async def update_preferences(body: NotificationPreferencesRequest, current_user=Depends(get_current_user)):
    db = get_db()
    oid = to_object_id(current_user["id"], "user_id")
    prefs = body.model_dump()
    await db.users.update_one(
        {"_id": oid},
        {"$set": {"notification_preferences": prefs, "updated_at": datetime.now(timezone.utc)}},
    )
    return success_response({"preferences": prefs})


@router.get("/sessions")
async def get_sessions(current_user=Depends(get_current_user)):
    db = get_db()
    oid = to_object_id(current_user["id"], "user_id")
    sessions = await db.user_sessions.find({"user_id": oid}).sort("created_at", -1).to_list(length=10)
    items = []
    for idx, s in enumerate(sessions):
        items.append(
            {
                "id": str(s["_id"]),
                "device": s.get("device", "Chrome on Windows"),
                "location": s.get("location", "India"),
                "ip_address": s.get("ip_address", "127.0.0.1"),
                "status": "Active Now" if idx == 0 and s.get("status") == "Active Now" else "Signed Out",
                "created_at": s.get("created_at"),
            }
        )
    return success_response({"sessions": items})


@router.post("/logout-other-sessions")
async def logout_other_sessions(current_user=Depends(get_current_user)):
    db = get_db()
    oid = to_object_id(current_user["id"], "user_id")
    sessions = await db.user_sessions.find({"user_id": oid}).sort("created_at", -1).to_list(length=20)
    if len(sessions) > 1:
        other_ids = [s["_id"] for s in sessions[1:]]
        await db.user_sessions.update_many(
            {"_id": {"$in": other_ids}},
            {"$set": {"status": "Signed Out"}},
        )
    return success_response({"message": "All other sessions have been signed out."})
