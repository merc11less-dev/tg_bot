import asyncio
from aiogram import Bot, Dispatcher
from aiogram.loggers import dispatcher
from aiogram.types import Message

bot = Bot(token='8328598071:AAFFuZmwcni89OfuX_K34qjJa2vf-vJeCi4')
dp = Dispatcher()

@dp.message()
async def start(message: Message):
    await message.answer('nazar_loh')

async def main():
    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
