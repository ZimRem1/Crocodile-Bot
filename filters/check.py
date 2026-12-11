from aiogram.filters import BaseFilter
from aiogram.types import CallbackQuery, Message

from config import ADMIN_ID


class SplitCheck(BaseFilter):
    async def __call__(self, callback: CallbackQuery) -> bool:
        if callback.data is None:
            await callback.answer('Неверные данные!', show_alert=True)
            return False

        return True

class UserCheck(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        if message.from_user is None:
            return False
        return True


class AdminCheck(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        if message.from_user is None:
            return False

        if message.from_user.id in ADMIN_ID:
            return True
        return False
