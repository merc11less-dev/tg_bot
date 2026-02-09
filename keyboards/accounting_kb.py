from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder

def account_kb():
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text='💰 Бюджет'))
    builder.add(KeyboardButton(text='💸 Записать траты'))
    builder.add(KeyboardButton(text='💰 Установить месячный бюджет'))
    builder.add(KeyboardButton(text='📈 Статистика'))
    builder.add(KeyboardButton(text='🔄Обнулить недельный период'))
    builder.add(KeyboardButton(text='🔄Обнулить месячный период'))

    builder.adjust(1)
    return builder.as_markup(
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Воспользуйтесь меню:"
    )
