from aiogram import Router
from aiogram.types import ChatMemberUpdated
from services.chat_service import ChatService


router = Router()

@router.my_chat_member()
async def on_bot_status_change(
    event: ChatMemberUpdated,
    chat_service: ChatService
):
    chat = event.chat

    new_status = event.new_chat_member.status

    # Бота добавили или вернули в чат
    if new_status in ("member", "administrator"):
        await chat_service.save_chat(
            chat_id=chat.id,
            title=chat.title or chat.full_name,
            username=chat.username
        )

    # Бота удалили или заблокировали
    elif new_status in ("left", "kicked"):
        await chat_service.deactivate_chat(chat.id)
