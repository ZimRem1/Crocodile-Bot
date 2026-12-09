from database.connection import Database


class GameRepository:
    def __init__(self, db: Database):
        self.db = db

    async def create_game(self, chat_id: int, host_id: int, word: str) -> int | None:
        async with self.db.transaction() as conn:
            async with conn.execute( # type: ignore
                """
                INSERT INTO games (chat_id, host_id, word)
                VALUES (?, ?, ?)
                ON CONFLICT(chat_id) WHERE status = 'active' DO NOTHING
                """,
                (chat_id, host_id, word),
            ) as cur:
                if cur.rowcount == 0:
                    return None

                return cur.lastrowid

    async def get_game(self, game_id: int):
        return await self.db.fetch_one(
            "SELECT * FROM games WHERE game_id = ?",
            (game_id,)
        )

    async def get_active_game(self, chat_id: int):
        return await self.db.fetch_one(
            """
            SELECT * FROM games
            WHERE chat_id = ? AND status = 'active'
            """,
            (chat_id,)
        )

    async def get_active_games(self):
        return await self.db.fetch_all(
            """
            SELECT * FROM games
            WHERE status = 'active'
            """,
        )

    async def expire_game(self, game_id: int) -> bool:
        async with self.db.transaction() as conn:
            assert conn is not None
            async with conn.execute(
                """
                UPDATE games
                SET status = 'expired'
                WHERE game_id = ? AND status = 'active'
                """,
                (game_id,)
            ) as cursor:
                return cursor.rowcount == 1

    async def update_word(self, game_id: int, word: str) -> bool:
        async with self.db.transaction() as conn:
            async with conn.execute( # type: ignore
                """
                UPDATE games
                SET word = ?
                WHERE game_id = ? AND status = 'active'
                """,
                (word, game_id)
            ) as cur:
                return cur.rowcount == 1

    async def finish_game(self, game_id: int, winner_id: int) -> bool:
        async with self.db.transaction() as conn:
            async with conn.execute( # type: ignore
                """
                UPDATE games
                SET status = 'won',
                    winner_id = ?
                WHERE game_id = ? AND status = 'active'
                """,
                (winner_id, game_id)
            ) as cursor:
                return cursor.rowcount > 0

    async def get_games(self, chat_id: int):
        return await self.db.fetch_all(
            """
            SELECT * FROM games
            WHERE chat_id = ?
            ORDER BY started_at DESC
            """,
            (chat_id,)
        )

    async def set_custom_word(
        self,
        game_id: int,
        host_id: int,
        word: str
    ) -> bool:
        async with self.db.transaction() as conn:
            async with conn.execute( # type: ignore
                """
                UPDATE games
                SET word = ?
                WHERE game_id = ?
                AND host_id = ?
                AND status = 'active'
                """,
                (word, game_id, host_id)
            ) as cursor:
                return cursor.rowcount == 1

    async def stop_game(self, game_id: int, host_id: int) -> bool:
        async with self.db.transaction() as conn:
            async with conn.execute(  # type: ignore
                """
                UPDATE games
                SET status = 'stopped'
                WHERE game_id = ?
                AND host_id = ?
                AND status = 'active'
                """,
                (game_id, host_id)
            ) as cursor:
                return cursor.rowcount == 1
