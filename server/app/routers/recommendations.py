from fastapi import APIRouter, Depends

from app.core.database import get_db
from app.core.deps import require_roles
from app.services.recommendation import generate_recommendations
from app.utils.serializers import success_response

router = APIRouter(prefix="/recommendations", tags=["Personalized Recommendations"])


@router.get("")
async def get_my_recommendations(current_user=Depends(require_roles("student"))):
    db = get_db()
    data = await generate_recommendations(db, current_user["id"])
    return success_response(data)
