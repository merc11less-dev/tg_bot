from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from db_handler.categories import Category
from api.dependencies import get_current_user
from db_handler.users import User


router = APIRouter(prefix="/api/expenses", tags=["Траты"])

class ExpenseCreate(BaseModel):
    amount: int
    category: str


@router.post("")
async def create_expense(
        expense: ExpenseCreate,
        user: User = Depends(get_current_user)
):

    if expense.amount <= 0:
        raise HTTPException(
            status_code=400,
            detail="Сумма должна быть > 0"
        )

    if not expense.category.strip:
        raise HTTPException(
            status_code=400,
            detail="Укажите категорию"
        )

    await user.spend(expense.amount)
    await Category.add_spend(user.telegram_id, expense.category, expense.amount)

    stats = await Category.get_stats(user.telegram_id)

    return {
        "user": {
            "budget": user.budget,
            "spent_month": user.sum_spend_month,
            "spent_week": user.sum_spend_week,
            "balance_week": user.sum_balance_week,
            "spent_day": user.sum_spend_week,
        },
        "categories": {
            "categories": stats,
            "message": "Трата добавлена"
        }
    }