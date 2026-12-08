from database.connection import Database


class UserRepository:
    def __init__(self, db: Database):
        self.db = db

    async def add_user(
        self,
        user_id: int,
        full_name: str,
        username: str | None = None
    ):
        async with self.db.transaction() as conn:
            await conn.execute( # type: ignore
                """
                INSERT INTO users (user_id, full_name, username)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    full_name = excluded.full_name,
                    username = excluded.username
                """,
                (user_id, full_name, username)
            )

