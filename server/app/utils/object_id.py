from bson import ObjectId
from app.core.errors import AppError


def is_valid_object_id(value: str) -> bool:
    return isinstance(value, str) and ObjectId.is_valid(value)


def to_object_id(value: str, field_name: str = "id") -> ObjectId:
    if not is_valid_object_id(value):
        raise AppError("INVALID_ID", f"Invalid ObjectId for '{field_name}'.", status_code=400)
    return ObjectId(value)
