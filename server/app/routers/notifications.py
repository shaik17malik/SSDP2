from fastapi import APIRouter, Depends

from app.core.database import get_db
from app.core.deps import get_current_user
from app.utils.object_id import to_object_id
from app.utils.serializers import serialize_list, success_response

router = APIRouter(prefix="/notifications", tags=["Notifications"])


@router.get("")
async def list_notifications(current_user=Depends(get_current_user)):
    db = get_db()
    oid = to_object_id(current_user["id"], "user_id")
    docs = await db.notifications.find({"user_id": oid}).sort("created_at", -1).to_list(length=40)
    unread_count = sum(1 for d in docs if not d.get("is_read", False))
    return success_response({"notifications": serialize_list(docs), "unread_count": unread_count})


@router.patch("/{notification_id}/read")
async def mark_read(notification_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    await db.notifications.update_one(
        {
            "_id": to_object_id(notification_id, "notification_id"),
            "user_id": to_object_id(current_user["id"], "user_id"),
        },
        {"$set": {"is_read": True}},
    )
    return success_response({"marked_read": True})


@router.post("/read-all")
async def mark_all_read(current_user=Depends(get_current_user)):
    db = get_db()
    await db.notifications.update_many(
        {"user_id": to_object_id(current_user["id"], "user_id"), "is_read": False},
        {"$set": {"is_read": True}},
    )
    return success_response({"marked_all_read": True})
