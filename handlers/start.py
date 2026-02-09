from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.utils.chat_action import ChatActionSender
from keyboards.accounting_kb import account_kb
from keyboards.all_kb import main_kb
from models.user_states import StatesGroup, UserStates
start_router = Router()

@start_router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer('Добро пожаловать!',
                         reply_markup=main_kb(message.from_user.id)
    )

@start_router.message(F.text=="📚 Учет бюджета")
async def budget_section(message: Message, state:FSMContext):
    await message.answer(
        'Раздел учета бюджета:',
              reply_markup=account_kb())

