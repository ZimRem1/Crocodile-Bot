from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def start_menu(bot_username: str) -> InlineKeyboardMarkup:
	builder = InlineKeyboardBuilder()
	builder.button(
		text="➕ Добавить игру в свой чат ",
		url=f"https://t.me/{bot_username.lstrip('@')}?startgroup=true",
	)
	return builder.as_markup()
