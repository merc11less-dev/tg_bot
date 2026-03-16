import logging
import os
from aiogram.types import BotCommand, BotCommandScopeDefault, MenuButtonWebApp, WebAppInfo
from aiohttp import web
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from create_bot import bot, dp, BASE_URL, WEBHOOK_PATH, HOST, PORT, admins, WEBAPP_URL
from handlers.start import start_router
from handlers.account_section import account_router
from api.routers import setup_routers

logger = logging.getLogger(__name__)


async def set_commands():
    commands = [BotCommand(command='start', description="Старт")]
    await bot.set_my_commands(commands, scope=BotCommandScopeDefault())


async def set_webapp_menu():
    """Установка кнопки для открытия мини-приложения"""
    menu_button = MenuButtonWebApp(
        text="📱 Бюджет Mini App",
        web_app=WebAppInfo(url=WEBAPP_URL)
    )
    await bot.set_chat_menu_button(menu_button=menu_button)


async def on_startup() -> None:
    await set_commands()
    await set_webapp_menu()
    await bot.set_webhook(f"{BASE_URL}{WEBHOOK_PATH}")

    # Отправляем сообщение только если есть админы
    if admins:
        try:
            await bot.send_message(chat_id=admins[0], text='✅ Бот запущен. Вебхук установлен.')
            logger.info(f"Уведомление отправлено админу {admins[0]}")
        except Exception as e:
            logger.error(f"Не удалось отправить сообщение админу: {e}")
    else:
        logger.warning("Список админов пуст, уведомление не отправлено")


async def on_shutdown() -> None:
    if admins:
        try:
            await bot.send_message(chat_id=admins[0], text='❌ Бот остановлен.')
        except Exception as e:
            logger.error(f"Не удалось отправить сообщение админу: {e}")

    await bot.delete_webhook(drop_pending_updates=True)
    await bot.session.close()


def main():
    # Подключаем роутеры бота
    dp.include_router(start_router)
    dp.include_router(account_router)
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    # Создаем aiohttp приложение
    app = web.Application()

    # Настраиваем вебхук для бота
    webhook_requests_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot
    )
    webhook_requests_handler.register(app, path=WEBHOOK_PATH)
    setup_application(app, dp, bot=bot)

    # Настраиваем API маршруты для мини-приложения
    setup_routers(app)

    # Обслуживаем статические файлы мини-приложения
    base_dir = os.path.dirname(os.path.abspath(__file__))
    miniapp_path = os.path.join(base_dir, 'miniapp')

    # Создаем папку, если её нет
    os.makedirs(miniapp_path, exist_ok=True)

    # Добавляем статический роут
    app.router.add_static('/static_miniapp/', path=miniapp_path, name='static_miniapp')

    # Явно обрабатываем корень мини-приложения
    async def serve_miniapp(request):
        return web.FileResponse(os.path.join(miniapp_path, 'account_section.html'))

    # Добавляем все необходимые маршруты
    app.router.add_get('/miniapp/', serve_miniapp)
    app.router.add_get('/miniapp/{tail:.*}', serve_miniapp)  # Это для обработки вложенных путей

    # Перенаправление с корня на мини-приложение
    async def root_redirect(request):
        raise web.HTTPFound('/miniapp/')

    app.router.add_get('/', root_redirect)

    logger.info(f"Запуск сервера на {HOST}:{PORT}")
    logger.info(f"Администраторы: {admins}")
    logger.info(f"Мини-приложение доступно по адресу: http://{HOST}:{PORT}/miniapp/")
    web.run_app(app, host=HOST, port=PORT)


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    main()