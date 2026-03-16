from api.dependencies import get_user, json_response
from db_handler.categories import Category
import logging

logger = logging.getLogger(__name__)


async def get_stats(request):
    """GET /api/categories/stats - получить статистику по категориям"""
    try:
        user = await get_user(request)
        stats = await Category.get_stats(user.telegram_id)

        # Сортируем по убыванию суммы
        sorted_stats = dict(sorted(stats.items(), key=lambda x: x[1], reverse=True))

        return json_response({
            'categories': sorted_stats,
            'total': sum(stats.values())
        })
    except Exception as e:
        logger.error(f"Error in get_stats: {e}")
        return json_response(str(e), status=500)