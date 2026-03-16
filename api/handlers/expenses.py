from api.dependencies import get_user, json_response
from db_handler.categories import Category
import logging

logger = logging.getLogger(__name__)


async def add_expense(request):
    """POST /api/expenses - добавить трату"""
    try:
        user = await get_user(request)
        data = await request.json()

        amount = data.get('amount')
        category = data.get('category', '').strip()

        if not amount or not isinstance(amount, (int, float)) or amount <= 0:
            return json_response("Некорректная сумма", status=400)

        if not category:
            return json_response("Укажите категорию", status=400)

        # Добавляем трату
        await user.spend(int(amount))
        await Category.add_spend(user.telegram_id, category, int(amount))

        # Получаем обновленную статистику
        stats = await Category.get_stats(user.telegram_id)

        return json_response({
            'user': {
                'budget': user.budget,
                'spent_month': user.sum_spend_month,
                'balance_month': user.cash_balance_month,
                'spent_week': user.sum_spend_week,
                'balance_week': user.cash_balance_week,
                'spent_day': user.sum_spend_day
            },
            'categories': stats
        }, message="✅ Трата добавлена")
    except Exception as e:
        logger.error(f"Error in add_expense: {e}")
        return json_response(str(e), status=500)