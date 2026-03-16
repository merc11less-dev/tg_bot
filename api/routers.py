from aiohttp import web
from api.handlers import budget, expenses, categories, reset
import logging

logger = logging.getLogger(__name__)


def setup_routers(app: web.Application):
    """Настройка всех API маршрутов"""

    # Бюджет
    app.router.add_get('/api/budget', budget.get_budget)
    app.router.add_post('/api/budget', budget.set_budget)

    # Траты
    app.router.add_post('/api/expenses', expenses.add_expense)

    # Категории
    app.router.add_get('/api/categories/stats', categories.get_stats)

    # Сбросы
    app.router.add_post('/api/reset/week', reset.reset_week)
    app.router.add_post('/api/reset/month', reset.reset_month)

    # Health check
    async def health_check(request):
        return web.json_response({'status': 'ok', 'service': 'budget-bot-api'})

    async def handle_webapp_data(request):
        try:
            data = await request.json()
            logger.info(f"Получены данные из мини-приложения: {data}")

            # Здесь можно обработать данные и отправить ответ
            # Например, сохранить в базу данных или отправить сообщение пользователю

            return web.json_response({"status": "ok", "message": "Данные получены"})
        except Exception as e:
            logger.error(f"Ошибка обработки данных: {e}")
            return web.json_response({"status": "error", "message": str(e)}, status=500)

    app.router.add_post('/api/webapp-data', handle_webapp_data)

    app.router.add_get('/api/health', health_check)

    logger.info("✅ API routes configured")