from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from bson import ObjectId


def serialize_value(val: Any) -> Any:
    if isinstance(val, ObjectId):
        return str(val)
    if isinstance(val, datetime):
        if val.tzinfo is None:
            val = val.replace(tzinfo=timezone.utc)
        return val.isoformat().replace("+00:00", "Z")
    if isinstance(val, list):
        return [serialize_value(v) for v in val]
    if isinstance(val, dict):
        return {k: serialize_value(v) for k, v in val.items()}
    return val


def serialize_doc(doc: Optional[Dict[str, Any]], exclude: Optional[List[str]] = None) -> Optional[Dict[str, Any]]:
    if doc is None:
        return None
    skip = set(exclude or [])
    out: Dict[str, Any] = {}
    for k, v in doc.items():
        if k in skip:
            continue
        if k == "_id":
            out["id"] = str(v)
        else:
            out[k] = serialize_value(v)
    return out


def serialize_list(docs: List[Dict[str, Any]], exclude: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    return [serialize_doc(d, exclude=exclude) for d in docs]


def success_response(data: Any, meta: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    meta_payload = {"timestamp": now}
    if meta:
        meta_payload.update(meta)
    return {
        "success": True,
        "data": serialize_value(data),
        "meta": meta_payload,
    }
