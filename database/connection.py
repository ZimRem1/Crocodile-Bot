import asyncio
from contextlib import asynccontextmanager

import aiosqlite

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    full_name TEXT,
    username TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS chats (
    chat_id INTEGER PRIMARY KEY,
    title TEXT,
    username TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS games (
    game_id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER NOT NULL,
    host_id INTEGER NOT NULL,
    word TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    winner_id INTEGER,
    started_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_games_chat_status
ON games(chat_id, status);

CREATE UNIQUE INDEX IF NOT EXISTS idx_one_active_game_per_chat
ON games(chat_id)
WHERE status = 'active';
"""


class Database:
    def __init__(self, path: str):
        self.path = path
        self._conn: aiosqlite.Connection | None = None
        self._lock = asyncio.Lock()

    async def connect(self):
        self._conn = await aiosqlite.connect(self.path)
        self._conn.row_factory = aiosqlite.Row
        await self._conn.execute("PRAGMA journal_mode=WAL")
        await self._conn.execute("PRAGMA synchronous=NORMAL")
        await self._conn.execute("PRAGMA foreign_keys=ON")
        await self._conn.execute("PRAGMA busy_timeout=5000")
        await self._conn.executescript(SCHEMA)
        await self._conn.commit()

    async def close(self):
        if self._conn:
            await self._conn.close()
            self._conn = None

    async def fetch_one(self, query: str, params: tuple = ()):
        async with self._lock:
            assert self._conn is not None
            async with self._conn.execute(query, params) as cursor:
                return await cursor.fetchone()

    async def fetch_all(self, query: str, params: tuple = ()):
        async with self._lock:
            assert self._conn is not None
            async with self._conn.execute(query, params) as cursor:
                return await cursor.fetchall()

    @asynccontextmanager
    async def transaction(self):
        async with self._lock:
            try:
                yield self._conn
                assert self._conn is not None
                await self._conn.commit()
            except BaseException:
                assert self._conn is not None
                await self._conn.rollback()
                raise
