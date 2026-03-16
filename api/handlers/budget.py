from api.dependencies import get_user, json_response
import logging

logger = logging.getLogger(__name__)


async def get_budget(request):
    """GET /api/budget - получить информацию о бюджете"""
    try:
        user = await get_user(request)

        return json_response({
            'telegram_id': user.telegram_id,
            'budget': user.budget,
            'spent_month': user.sum_spend_month,
            'balance_month': user.cash_balance_month,
            'spent_week': user.sum_spend_week,
            'balance_week': user.cash_balance_week,
            'spent_day': user.sum_spend_day
        })
    except Exception as e:
        logger.error(f"Error in get_budget: {e}")
        return json_response(str(e), status=500)


async def set_budget(request):
    """POST /api/budget - установить бюджет"""
    try:
        user = await get_user(request)
        data = await request.json()

        amount = data.get('amount')
        if not amount or not isinstance(amount, (int, float)) or amount < 0:
            return json_response("Invalid amount", status=400)

        await user.set_budget(int(amount))

        return json_response({
            'budget': user.budget,
            'balance_month': user.cash_balance_month,
            'balance_week': user.cash_balance_week
        }, message="Бюджет успешно установлен")
    except Exception as e:
        logger.error(f"Error in set_budget: {e}")
        return json_response(str(e), status=500)