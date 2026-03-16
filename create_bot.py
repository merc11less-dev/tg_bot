import logging
import os
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage
from decouple import config

admins_str = os.getenv('ADMINS', '')
if admins_str:
    # Разделяем по запятой и преобразуем в int, убираем пробелы
    admins = [int(admin_id.strip()) for admin_id in admins_str.split(',') if admin_id.strip()]
else:
    admins = []  # Пустой список, если нет админов
logging.basicConfig(level=logging.DEBUG)
storage = MemoryStorage()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

storage = MemoryStorage()
BOT_TOKEN = config('BOT_TOKEN')
HOST = config('HOST')
PORT = int(config('PORT'))
WEBHOOK_PATH = f'/{BOT_TOKEN}'
BASE_URL = config('BASE_URL')

WEBAPP_URL = config('WEBAPP_URL')

bot = Bot(token=BOT_TOKEN,
          default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)
dp = Dispatcher(storage=storage)



