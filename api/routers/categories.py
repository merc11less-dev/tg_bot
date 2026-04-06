from fastapi import APIRouter, Depends
from api.dependencies import get_current_user
from db_handler.users import User
from db_handler.categories import Category
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/categories", tags=["Категории"])

router.get("/stats")
async def get_stats(user: User = Depends(get_current_user)):
    stats = await Category.get_stats(user)
    sorted_stats = dict(sorted(stats.items(), key=lambda item: item[1], reverse=True))

    return {
        "stats": sorted_stats,
        "total": sum(stats.values())
    }