from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def word_menu(game_id: int, bot_username: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(
        text="👀 Показать слово",
        callback_data=f"word:show:{game_id}",
        style="primary"
    )
    builder.button(
        text="🔄 Другое слово",
        callback_data=f"word:change:{game_id}",
        style="success"
    )

    builder.button(
		text="✍️ Создать своё слово",
		url=f"https://t.me/{bot_username}?start=custom_word_{game_id}"
	)

    builder.adjust(1)
    return builder.as_markup()


def become_host_kb(game_id: int) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(
        text="🎤 Стать ведущим",
        callback_data=f"become_host:{game_id}",
        style="success"
    )

    return builder.as_markup()
