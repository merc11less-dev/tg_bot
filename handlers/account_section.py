from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, ReplyKeyboardRemove
from keyboards.accounting_kb import account_kb
from models.user_states import UserStates
from db_handler.database import AsyncSessionLocal
from sqlalchemy import select
from db_handler.categories import Category
from db_handler.users import User



def extract_number(text):
    try:
        number = int(text.strip())
        return number
    except ValueError:
        print('Введите корректное число.')
        return None

account_router = Router()

@account_router.message(F.text=='📚 Учет бюджета')
async def budget_section(message: Message):
    await message.answer('Раздел учета бюджета:',
                         reply_markup=account_kb()
    )

@account_router.message(F.text == '💰 Бюджет')
async def show_budget(message: Message):
    user = await User.get_or_create(message.from_user.id)
    text = (
        f"💰 Месячный бюджет: {user.budget} ₽\n\n"
        f"📅 За месяц:\n"
        f"  • Потрачено: {user.sum_spend_month} ₽\n"
        f"  • Остаток: {user.cash_balance_month} ₽\n\n"
        f"📆 За неделю:\n"
        f"  • Потрачено: {user.sum_spend_week} ₽\n"
        f"  • Остаток: {user.cash_balance_week} ₽\n\n"
        f"🕒 За день:\n"
        f"  • Потрачено: {user.sum_spend_day} ₽"
    )
    await message.answer(text, reply_markup=account_kb())


@account_router.message(F.text=='💸 Записать траты')
async def start_expense_questionnaire(message: Message, state: FSMContext):
    await message.answer('💸 Укажите сумму траты: ')
    await state.set_state(UserStates.waiting_spend_amount)

@account_router.message(UserStates.waiting_spend_amount)
async def process_amount(message: Message, state: FSMContext):
    amount = extract_number(message.text)
    if not amount:
        await message.reply("Введите корректное число.")
        return
    await state.update_data(amount=amount)
    await message.answer('Укажите категорию')
    await state.set_state(UserStates.waiting_category)

@account_router.message(UserStates.waiting_category)
async def process_category(message: Message, state: FSMContext):
    data = await state.get_data()
    amount = data['amount']
    category_name = message.text.strip()
    user = await User.get_or_create(message.from_user.id)
    await user.spend(amount)
    await Category.add_spend(user.telegram_id, category_name, amount)
    await message.answer(f"✅ Записано:\n{amount} ₽ — {category_name}", reply_markup=account_kb())
    await state.clear()

@account_router.message(F.text=='💰 Установить месячный бюджет')
async def start_set_budget(message: Message, state: FSMContext):
    await message.answer('Введите сумму месячного бюджета: ')
    await state.set_state(UserStates.waiting_budget_amount)

@account_router.message(UserStates.waiting_budget_amount)
async def process_budget_amount(message: Message, state: FSMContext):
    amount = extract_number(message.text)
    if not amount:
        await message.reply("Введите корректное число")
        return
    user = await User.get_or_create(message.from_user.id)
    await user.set_budget(amount)
    await message.answer(f"💰 Месячный бюджет установлен: {amount} ₽", reply_markup=account_kb())
    await state.clear()

@account_router.message(F.text == "📈 Статистика")
async def show_stats(message: Message):
    stats = await Category.get_stats(message.from_user.id)
    if not stats:
        text = "📊 Пока нет трат"
    else:
        text = "📊 Статистика по категориям:\n"
        for cat, amt in sorted(stats.items(), key=lambda x: x[1], reverse=True):
            text += f"{cat} — {amt} ₽\n"
    await message.answer(text, reply_markup=account_kb())

@account_router.message(F.text == '🔄Обнулить недельный период')
async def reset_weekly(message: Message):
    user = await User.get_or_create(message.from_user.id)
    await user.reset_week()
    await message.answer('🔄 Недельный период обновлен.', reply_markup=account_kb())


@account_router.message(F.text == '🔄Обнулить месячный период')
async def reset_monthly(message: Message):
    user = await User.get_or_create(message.from_user.id)
    await user.set_budget(0)
    await message.answer('🔄 Месячный период обновлен.', reply_markup=account_kb())



