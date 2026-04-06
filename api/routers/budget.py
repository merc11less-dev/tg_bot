from fastapi import Depends, HTTPException, APIRouter
from api.dependencies import get_current_user
from db_handler.users import User
from typing import Any, Dict


router = APIRouter(prefix="/api/budget", tags=["Бюджет"])


@router.get("")
async def get_budget(user: User = Depends(get_current_user)):
    return {
        "telegram_id": user.telegram_id,
        "budget": user.budget,
        "spent_month": user.sum_spend_month,
        "balance_month": user.cash_balance_month,
        "spent_week": user.sum_spend_week,
        "balance_week": user.cash_balance_week,
        "spent_day": user.sum_spend_day
    }


@router.post("")
async def set_budget(
    amount: int,
    user: User = Depends(get_current_user)
):

    if amount < 0:
        raise HTTPException(status_code=400, detail="Negative amount")

    await user.set_budget(amount)
    return {
        "budget": user.budget,
        "balance_month": user.cash_balance_month,
        "balance_week": user.cash_balance_week,
        "message": f"Бюджет установлен: {amount} руб."
    }