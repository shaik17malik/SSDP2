from datetime import datetime, timezone
from motor.motor_asyncio import AsyncIOMotorDatabase
from app.utils.object_id import to_object_id


async def create_notification(
    db: AsyncIOMotorDatabase,
    user_id: str,
    title: str,
    message: str,
    kind: str = "info",
    link: str = "/student",
) -> None:
    await db.notifications.insert_one(
        {
            "user_id": to_object_id(user_id, "user_id"),
            "title": title,
            "message": message,
            "kind": kind,
            "link": link,
            "is_read": False,
            "created_at": datetime.now(timezone.utc),
        }
    )
