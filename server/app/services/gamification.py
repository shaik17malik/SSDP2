from datetime import datetime, timezone
from typing import Any, Dict
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.errors import DuplicateKeyError
from app.utils.object_id import to_object_id


def calculate_level(points: int) -> Dict[str, Any]:
    level = max(1, (points // 100) + 1)
    titles = [
        "Foundation Learner",
        "Aptitude Practitioner",
        "Placement Contender",
        "Placement Ready",
        "Campus Topper",
    ]
    title = titles[min(level - 1, len(titles) - 1)]
    next_level_points = level * 100
    return {
        "level": level,
        "level_title": title,
        "points_to_next_level": max(0, next_level_points - points),
        "next_level_points": next_level_points,
    }


async def award_points(
    db: AsyncIOMotorDatabase,
    user_id: str,
    event_key: str,
    points: int,
    reason: str,
    category: str = "general",
) -> bool:
    oid = to_object_id(user_id, "user_id")
    now = datetime.now(timezone.utc)
    try:
        await db.points_ledger.insert_one(
            {
                "user_id": oid,
                "event_key": event_key,
                "points": points,
                "reason": reason,
                "category": category,
                "created_at": now,
            }
        )
    except DuplicateKeyError:
        return False

    user = await db.users.find_one({"_id": oid})
    current_points = int(user.get("points", 0)) if user else 0
    await db.users.update_one(
        {"_id": oid},
        {"$set": {"points": current_points + points, "last_activity_at": now}},
    )
    return True
