from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

start_router = Router()

@start_router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer('nazar_lox')

@start_router.message(Command('ksyusha'))
async def cmd_start_2(message: Message):
    await message.answer('WLYUXA!!!')

@start_router.message(F.text == 'pitka')
async def cmd_start_3(message: Message):
    await message.answer('Talalaev')

