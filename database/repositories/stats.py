from database.connection import Database


class StatsRepository:
    def __init__(self, db: Database):
        self.db = db

    async def get_stats(self):
        return await self.db.fetch_one("""
            WITH t AS (
                SELECT datetime('now', '-1 day') AS day,
                    datetime('now', '-7 days') AS week
            )
            SELECT
                (SELECT COUNT(*) FROM users) AS users_total,
                (SELECT COUNT(*) FROM users WHERE is_active = 1) AS users_active,
                (SELECT COUNT(*) FROM users, t WHERE created_at >= t.day) AS users_day,
                (SELECT COUNT(*) FROM users, t WHERE created_at >= t.week) AS users_week,

                (SELECT COUNT(*) FROM chats) AS chats_total,
                (SELECT COUNT(*) FROM chats WHERE is_active = 1) AS chats_active,
                (SELECT COUNT(*) FROM chats, t WHERE created_at >= t.day) AS chats_day,
                (SELECT COUNT(*) FROM chats, t WHERE created_at >= t.week) AS chats_week,

                (SELECT COUNT(*) FROM games) AS games_total,
                (SELECT COUNT(*) FROM games, t WHERE started_at >= t.day) AS games_day,
                (SELECT COUNT(*) FROM games, t WHERE started_at >= t.week) AS games_week,
                (SELECT COUNT(*) FROM games WHERE status = 'active') AS games_now,
                (SELECT COUNT(*) FROM games WHERE status != 'active') AS games_finished,
                (SELECT COUNT(*) FROM games WHERE winner_id IS NOT NULL) AS games_won,

                (SELECT COUNT(DISTINCT chat_id) FROM games, t
                WHERE started_at >= t.week) AS playing_chats_week,
                (SELECT COUNT(DISTINCT host_id) FROM games) AS hosts,
                (SELECT COUNT(DISTINCT winner_id) FROM games) AS winners
        """)

    async def get_top_chats(self):
        return await self.db.fetch_all("""
            SELECT COALESCE(c.title, 'id ' || g.chat_id) AS name, COUNT(*) AS cnt
            FROM games g
            LEFT JOIN chats c ON c.chat_id = g.chat_id
            WHERE g.started_at >= datetime('now', '-7 days')
            GROUP BY g.chat_id
            ORDER BY cnt DESC
            LIMIT 5
        """)

    async def get_top_winners(self):
        return await self.db.fetch_all("""
            SELECT COALESCE(u.full_name, 'id ' || g.winner_id) AS name, COUNT(*) AS cnt
            FROM games g
            LEFT JOIN users u ON u.user_id = g.winner_id
            WHERE g.winner_id IS NOT NULL
            GROUP BY g.winner_id
            ORDER BY cnt DESC
            LIMIT 5
        """)
