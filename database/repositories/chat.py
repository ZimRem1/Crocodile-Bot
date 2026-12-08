from database.connection import Database


class ChatRepository:
    def __init__(self, db: Database):
        self.db = db

    async def add_chat(
        self,
        chat_id: int,
        title: str,
        username: str | None = None
    ):
        async with self.db.transaction() as conn:
            await conn.execute( # type: ignore
                """
                INSERT INTO chats (chat_id, title, username)
                VALUES (?, ?, ?)
                ON CONFLICT(chat_id) DO UPDATE SET
                    title = excluded.title,
                    username = excluded.username
                """,
                (chat_id, title, username)
            )

    async def deactivate_chat(self, chat_id: int):
        async with self.db.transaction() as conn:
            await conn.execute( # type: ignore
                """
                UPDATE chats
                SET is_active = 0
                WHERE chat_id = ?
                """,
                (chat_id,)
            )
