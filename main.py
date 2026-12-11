import asyncio
from aiogram import Dispatcher, Bot
from aiogram.client.default import DefaultBotProperties

from config import TOKEN
from database.connection import Database
from database.repositories.games import GameRepository

from database.repositories.stats import StatsRepository
from services.game_service import GameService
from services.stats_service import StatsService
from services.timer_service import GameTimer

from handlers.user import router as user_router
from handlers.chat_member import router as chat_member_router
from handlers.admin import router as admin_router



dp = Dispatcher()
db = Database("database/database.db")


async def main():
    bot = Bot(
        token=TOKEN,
        default=DefaultBotProperties(parse_mode="HTML")
    )

    await db.connect()

    games_repository = GameRepository(db)
    game_timer = GameTimer(bot, games_repository)

    game_service = GameService(
        repository=games_repository,
        timer=game_timer
    )

    dp["game_service"] = game_service
    dp["stats"] = StatsService(StatsRepository(db))

    dp.include_router(user_router)
    dp.include_router(admin_router)
    dp.include_router(chat_member_router)

    await game_timer.restore_timers()

    try:
        await dp.start_polling(bot)
    finally:
        for task in game_timer.tasks.values():
            task.cancel()

        await db.close()

if __name__ == '__main__':
    try:
        print('Бот запущен!')
        asyncio.run(main())
    except KeyboardInterrupt:
        print('Бот успешно выключен')
