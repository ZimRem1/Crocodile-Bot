from dataclasses import dataclass
from datetime import datetime, timezone

from data.ru import BECOME_HOST_ERROR_TEXT, BECOME_HOST_GAME_NOT_FOUND_TEXT, BECOME_HOST_GAME_STARTED_TEXT, BECOME_HOST_WAIT_TEXT, BECOME_HOST_WRONG_CHAT_TEXT, CHANGE_WORD_ERROR_TEXT, FINISHED_GAME_TEXT, GAME_NOT_FOUND_TEXT, GAME_TEXT, NEW_WORD_TEXT, NOT_HOST_TEXT, UNKNOWN_ACTION_TEXT, WORD_TEXT, WRONG_CHAT_TEXT
from database.repositories.games import GameRepository
from services.timer_service import GameTimer
from services.word_service import get_random_word

@dataclass(frozen=True)
class GameContext:
    chat_id: int
    host_id: int


@dataclass(frozen=True)
class GameResult:
    text: str
    success: bool = False
    game_id: int | None = None


class GameService:
    def __init__(self, repository: GameRepository, timer: GameTimer):
        self.db = repository
        self.timer = timer

    async def start_game(self, ctx: GameContext) -> int | None:
        word = get_random_word()

        game_id = await self.db.create_game(
            chat_id=ctx.chat_id,
            host_id=ctx.host_id,
            word=word
        )

        if game_id is None:
            return None

        game = await self.db.get_game(game_id)

        if game is None:
            return None

        await self.timer.start_timer(
            game_id=game_id,
            chat_id=ctx.chat_id,
            started_at=game["started_at"]
        )

        return game_id

    async def word_action(
        self,
        context: GameContext,
        game_id: int,
        action: str
    ) -> GameResult:

        game = await self.db.get_game(game_id)

        if not game or game["status"] != "active":
            return GameResult(text=GAME_NOT_FOUND_TEXT)

        if game["chat_id"] != context.chat_id:
            return GameResult(text=WRONG_CHAT_TEXT)

        if game["host_id"] != context.host_id:
            return GameResult(text=NOT_HOST_TEXT)

        if action == "show":
            return GameResult(
                text=WORD_TEXT.format(word=game["word"]),
                success=True
            )

        elif action == "change":
            word = get_random_word()
            updated = await self.db.update_word(game_id, word)

            if not updated:
                return GameResult(text=CHANGE_WORD_ERROR_TEXT)

            return GameResult(
                text=NEW_WORD_TEXT.format(word=word),
                success=True
            )

        return GameResult(text=UNKNOWN_ACTION_TEXT)

    async def check_word(
        self,
        chat_id: int,
        user_id: int,
        full_name: str,
        answer: str
    ) -> GameResult | None:
        game = await self.db.get_active_game(chat_id)

        if not game:
            return None

        correct_word = game["word"].strip().casefold().replace("ё", "е")
        user_answer = answer.strip().casefold().replace("ё", "е")

        if user_answer != correct_word:
            return None

        finished = await self.db.finish_game(
            game_id=game["game_id"],
            winner_id=user_id
        )

        if not finished:
            return None

        return GameResult(
            text=FINISHED_GAME_TEXT.format(
                name=full_name,
                word=game["word"]
            ),
            success=True,
            game_id=game["game_id"]
        )
    async def become_host(
        self,
        game_id: int,
        chat_id: int,
        user_id: int,
        message_date: datetime,
        host_name: str
    ) -> GameResult:
        game = await self.db.get_game(game_id)

        if not game or game["status"] != "won":
            return GameResult(text=BECOME_HOST_GAME_NOT_FOUND_TEXT)

        if game["chat_id"] != chat_id:
            return GameResult(text=BECOME_HOST_WRONG_CHAT_TEXT)

        elapsed = (
            datetime.now(timezone.utc) - message_date
        ).total_seconds()

        if elapsed < 4 and game["winner_id"] != user_id:
            return GameResult(text=BECOME_HOST_WAIT_TEXT)

        if await self.db.get_active_game(chat_id):
            return GameResult(text=BECOME_HOST_GAME_STARTED_TEXT)

        new_game_id = await self.start_game(
            GameContext(
                chat_id=chat_id,
                host_id=user_id
            )
        )

        if not new_game_id:
            return GameResult(text=BECOME_HOST_ERROR_TEXT)

        return GameResult(
            text=GAME_TEXT.format(name=host_name),
            success=True,
            game_id=new_game_id
        )

    async def can_set_custom_word(
        self,
        game_id: int,
        user_id: int
    ) -> bool:
        game = await self.db.get_game(game_id)

        return bool(
            game
            and game["status"] == "active"
            and game["host_id"] == user_id
        )


    async def set_custom_word(
        self,
        game_id: int,
        user_id: int,
        word: str
    ) -> bool:
        return await self.db.set_custom_word(
            game_id=game_id,
            host_id=user_id,
            word=word
        )

    async def stop_game(self, chat_id: int, user_id: int) -> GameResult:
        game = await self.db.get_active_game(chat_id)

        if not game:
            return GameResult(text="❌ Сейчас нет активной игры!")
        stopped = await self.db.stop_game(
            game_id=game["game_id"],
            host_id=user_id
        )

        if not stopped:
            return GameResult(text="❌ Не удалось остановить игру!")

        self.timer.cancel_timer(game["game_id"])

        return GameResult(
            text="🛑 Ведущий остановил игру!",
            success=True
        )
