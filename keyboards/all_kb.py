from aiogram.types import KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import ReplyKeyboardBuilder
from create_bot import admins
from keyboards import accounting_kb

def main_kb(user_telegram_id: int):
    builder = ReplyKeyboardBuilder()
    builder.add(KeyboardButton(text="📖 О нас"))
    builder.add(KeyboardButton(text="📚 Учет бюджета"))
    if user_telegram_id in admins:
        builder.add(KeyboardButton(text="⚙️ Админ панель"))
    builder.adjust(1)
    return builder.as_markup(
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Воспользуйтесь меню:"
    )