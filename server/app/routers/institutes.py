from datetime import datetime, timezone
import re
from typing import Optional
from fastapi import APIRouter, Query
from pydantic import BaseModel, Field

from app.core.database import get_db
from app.core.errors import AppError
from app.utils.serializers import serialize_doc, success_response

router = APIRouter(prefix="/institutes", tags=["Institutes"])


class CreateInstituteRequest(BaseModel):
    name: str = Field(..., min_length=3, max_length=200)
    city: Optional[str] = Field(default="", max_length=80)
    state: Optional[str] = Field(default="", max_length=80)


def _make_code(name: str) -> str:
    tokens = re.findall(r"[a-zA-Z0-9]+", name.upper())
    if not tokens:
        return "INST"
    prefix = "".join(t[0] for t in tokens[:4])
    slug = re.sub(r"[^A-Z0-9]+", "", "".join(tokens))[:12]
    return f"{prefix}-{slug}"[:24]


@router.get("")
async def search_institutes(
    q: str = Query(default="", max_length=120),
    limit: int = Query(default=15, ge=1, le=50),
):
    db = get_db()
    query_str = q.strip()
    all_docs = await db.institutes.find({}).sort("name", 1).to_list(length=500)

    if query_str:
        q_lower = query_str.lower()
        q_tokens = [t for t in re.split(r"\s+", q_lower) if t]

        def score_match(doc):
            name = doc.get("name", "")
            name_lower = name.lower()
            city_lower = doc.get("city", "").lower()
            code_lower = doc.get("code", "").lower()
            haystack = f"{name_lower} {city_lower} {code_lower}"
            if not all(tok in haystack for tok in q_tokens):
                return None
            if name_lower.startswith(q_lower):
                return (0, name_lower)
            if any(w.startswith(q_lower) for w in re.split(r"[\s,.-]+", name_lower)):
                return (1, name_lower)
            return (2, name_lower)

        scored = []
        for d in all_docs:
            rank = score_match(d)
            if rank is not None:
                scored.append((rank, d))
        scored.sort(key=lambda pair: pair[0])
        matched = [pair[1] for pair in scored]
    else:
        matched = all_docs

    # Deduplicate by normalized institute name
    seen_names = set()
    unique_results = []
    for d in matched:
        norm = re.sub(r"\s+", " ", d.get("name", "").strip()).lower()
        if norm in seen_names:
            continue
        seen_names.add(norm)
        unique_results.append(serialize_doc(d))
        if len(unique_results) >= limit:
            break

    return success_response({"institutes": unique_results, "total": len(unique_results)})


@router.post("", status_code=201)
async def create_custom_institute(body: CreateInstituteRequest):
    db = get_db()
    clean_name = re.sub(r"\s+", " ", body.name.strip())
    if len(clean_name) < 3:
        raise AppError("INVALID_INSTITUTE_NAME", "Institute name must be at least 3 characters.", status_code=400)

    # Check case-insensitive duplicate first
    existing_all = await db.institutes.find({}).to_list(length=500)
    for doc in existing_all:
        if re.sub(r"\s+", " ", doc.get("name", "").strip()).lower() == clean_name.lower():
            return success_response({"institute": serialize_doc(doc), "created": False})

    base_code = _make_code(clean_name)
    code = base_code
    suffix = 1
    while await db.institutes.find_one({"code": code}):
        suffix += 1
        code = f"{base_code[:20]}-{suffix}"

    now = datetime.now(timezone.utc)
    new_doc = {
        "name": clean_name,
        "code": code,
        "city": (body.city or "").strip(),
        "state": (body.state or "").strip(),
        "is_custom": True,
        "created_at": now,
    }
    res = await db.institutes.insert_one(new_doc)
    new_doc["_id"] = res.inserted_id
    return success_response({"institute": serialize_doc(new_doc), "created": True})
