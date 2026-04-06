from fastapi import APIRouter, Depends
from api.dependencies import get_current_user
from db_handler.users import User
import logging


logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/reset", tags=["Сброс"])

@router.post("/week")
async def reset_week(user: User = Depends(get_current_user)):
    await user.reset_week()

    return {
        "budget": user.budget,
        "balance_week": user.cash_balance_week,
        "message": "Недельный период обновлен"
    }

@router.post("/month")
async def reset_month(user: User = Depends(get_current_user)):
    await user.reset_month()

    return {
        "budget": user.budget,
        "spent_month": user.sum_spend_month,
        "message": "Месячный период обновлен"
    }