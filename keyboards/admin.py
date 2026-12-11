from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def ADMIN_KB() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(
        text="📊 Статистика",
        callback_data="admin:stats",
        style="success"
    )

    return builder.as_markup()
