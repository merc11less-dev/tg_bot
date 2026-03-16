from api.dependencies import get_user, json_response
import logging

logger = logging.getLogger(__name__)


async def reset_week(request):
    """POST /api/reset/week - сбросить неделю"""
    try:
        user = await get_user(request)
        await user.reset_week()

        return json_response({
            'spent_week': user.sum_spend_week,
            'balance_week': user.cash_balance_week
        }, message="✅ Неделя обнулена")
    except Exception as e:
        logger.error(f"Error in reset_week: {e}")
        return json_response(str(e), status=500)


async def reset_month(request):
    """POST /api/reset/month - сбросить месяц"""
    try:
        user = await get_user(request)
        await user.reset_month()

        return json_response({
            'budget': user.budget,
            'spent_month': user.sum_spend_month,
            'balance_month': user.cash_balance_month
        }, message="✅ Месяц обнулен")
    except Exception as e:
        logger.error(f"Error in reset_month: {e}")
        return json_response(str(e), status=500)