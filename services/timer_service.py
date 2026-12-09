import asyncio
from datetime import datetime, timezone

from aiogram import Bot
import html

from data.ru import TIME_FINISHED_TEXT
from database.repositories.games import GameRepository
from keyboards.game import become_host_kb


class GameTimer:
    GAME_DURATION = 300

    def __init__(self, bot: Bot, repository: GameRepository):
        self.bot = bot
        self.repository = repository
        self.tasks = {}

    async def start_timer(
        self,
        game_id: int,
        chat_id: int,
        started_at: str
    ):
        task = asyncio.create_task(
            self._run_timer(game_id, chat_id, started_at)
        )

        self.tasks[game_id] = task

    async def _run_timer(
        self,
        game_id: int,
        chat_id: int,
        started_at: str
    ):
        try:
            start_time = datetime.fromisoformat(started_at)

            if start_time.tzinfo is None:
                start_time = start_time.replace(tzinfo=timezone.utc)

            elapsed = (
                datetime.now(timezone.utc) - start_time
            ).total_seconds()

            remaining = max(0, self.GAME_DURATION - elapsed)

            await asyncio.sleep(remaining)

            expired = await self.repository.expire_game(game_id)

            if expired:
                game = await self.repository.get_game(game_id)

                await self.bot.send_message(
                    chat_id,
                    TIME_FINISHED_TEXT.format(
                        word=html.escape(game["word"]) # type: ignore
                    ),
                    reply_markup=become_host_kb(game_id)
                )

        finally:
            self.tasks.pop(game_id, None)

    async def restore_timers(self):
        games = await self.repository.get_active_games()

        for game in games:
            await self.start_timer(
                game_id=game["game_id"],
                chat_id=game["chat_id"],
                started_at=game["started_at"]
            )
    def cancel_timer(self, game_id: int):
        task = self.tasks.pop(game_id, None)

        if task and not task.done():
            task.cancel()
            
