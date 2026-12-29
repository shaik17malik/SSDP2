from fastapi import APIRouter, Depends

from app.core.database import get_db
from app.core.deps import get_optional_user, require_roles
from app.services.gamification import calculate_level
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_list, success_response

router = APIRouter(tags=["Gamification & Leaderboard"])


@router.get("/achievements/badges")
async def list_badges(current_user=Depends(get_optional_user)):
    db = get_db()
    badges = await db.badges.find({}).sort("order", 1).to_list(length=50)
    earned_codes = set()
    earned_map = {}
    if current_user and current_user.get("role") == "student":
        user_badges = await db.user_badges.find(
            {"user_id": to_object_id(current_user["id"], "user_id")}
        ).to_list(length=50)
        for ub in user_badges:
            earned_codes.add(ub["badge_code"])
            earned_map[ub["badge_code"]] = ub.get("awarded_at")

    items = []
    for b in badges:
        doc = {
            "id": str(b["_id"]),
            "code": b["code"],
            "name": b["name"],
            "description": b["description"],
            "icon": b.get("icon", "award"),
            "tier": b.get("tier", "Bronze"),
            "earned": b["code"] in earned_codes,
            "awarded_at": earned_map.get(b["code"]),
        }
        items.append(doc)
    return success_response({"badges": items})


@router.get("/achievements/points")
async def my_points(current_user=Depends(require_roles("student"))):
    db = get_db()
    oid = to_object_id(current_user["id"], "user_id")
    user = await db.users.find_one({"_id": oid})
    points = int(user.get("points", 0)) if user else 0
    streak = int(user.get("streak_days", 1)) if user else 1
    ledger = await db.points_ledger.find({"user_id": oid}).sort("created_at", -1).to_list(length=100)
    level_info = calculate_level(points)
    return success_response(
        {
            "points": points,
            "streak_days": streak,
            **level_info,
            "ledger": serialize_list(ledger),
        }
    )


@router.get("/leaderboard")
async def get_leaderboard():
    db = get_db()
    students = (
        await db.users.find({"role": "student", "is_active": True})
        .sort("points", -1)
        .to_list(length=50)
    )
    entries = []
    for idx, st in enumerate(students, start=1):
        full_name = st.get("full_name", "Student")
        parts = full_name.split()
        masked_name = f"{parts[0]} {parts[-1][0]}." if len(parts) > 1 else parts[0]
        pts = int(st.get("points", 0))
        lvl = calculate_level(pts)
        entries.append(
            {
                "rank": idx,
                "display_name": masked_name,
                "branch": st.get("branch", "—"),
                "semester": st.get("semester", "—"),
                "points": pts,
                "level": lvl["level"],
                "level_title": lvl["level_title"],
            }
        )
    return success_response({"leaderboard": entries})
