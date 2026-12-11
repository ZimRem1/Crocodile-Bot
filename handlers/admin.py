from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message
from filters.check import AdminCheck
from keyboards.admin import ADMIN_KB
from services.stats_service import StatsService

router = Router()


@router.message(Command('admin'), AdminCheck())
async def admin_handler(message: Message):
    await message.answer("Админ-панель", reply_markup=ADMIN_KB())



@router.callback_query(F.data.in_({"admin:stats", "admin:menu"}))
async def admin_callback(
    callback: CallbackQuery,
    stats: StatsService
):

    if not isinstance(callback.message, Message):
        await callback.answer("Вызови /admin заново", show_alert=True)
        return

    text = await stats.build_stats_text()
    await callback.message.edit_text(text)
    await callback.answer()
