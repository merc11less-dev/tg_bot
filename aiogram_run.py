import asyncio
import logging
from aiogram.types import BotCommand, BotCommandScopeDefault
from aiohttp import web
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from create_bot import bot, dp, BASE_URL, WEBHOOK_PATH, HOST, PORT, admins
from handlers.start import start_router
from handlers.account_section import account_router
from handlers.questionnaire import questionnaire_router


async def set_commands():
    commands = [BotCommand(command='start', description="Старт")]
    await bot.set_my_commands(commands, scope=BotCommandScopeDefault())


async def on_startup() -> None:
    await set_commands()
    await bot.set_webhook(f"{BASE_URL}{WEBHOOK_PATH}")
    await bot.send_message(chat_id=admins, text='Бот запущен.')


async def on_shutdown() -> None:
    await bot.send_message(chat_id=admins, text='Бот остановлен.')
    await bot.delete_webhook(drop_pending_updates=True)
    await bot.session.close()


def main():
    dp.include_router(start_router)
    dp.include_router(account_router)
    dp.include_router(questionnaire_router)
    dp.startup.register(on_startup)
    dp.shutdown.register(on_shutdown)

    app = web.Application()

    webhook_requests_handler = SimpleRequestHandler(
        dispatcher=dp,
        bot=bot
    )

    webhook_requests_handler.register(app, path=WEBHOOK_PATH)
    setup_application(app, dp, bot=bot)

    # Запускаем без asyncio.run() - просто вызываем run_app
    web.run_app(app, host=HOST, port=PORT)


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    # Убираем asyncio.run() и делаем main() синхронной функцией
    main()