from html import escape

from database.repositories.stats import StatsRepository

class StatsService:
    def __init__(self, db: StatsRepository) -> None:
        self.db = db

    async def build_stats_text(self) -> str:
        s = await self.db.get_stats()
        top_chats = await self.db.get_top_chats()
        top_winners = await self.db.get_top_winners()

        win_rate = s["games_won"] / s["games_finished"] * 100 if s["games_finished"] else 0

        return (
            "<b>📊 Статистика</b>\n\n"
            "<b>👤 Пользователи</b>\n"
            f"Всего: {s['users_total']} (активных: {s['users_active']})\n"
            f"Новых за 24 ч / 7 дн: {s['users_day']} / {s['users_week']}\n\n"
            "<b>💬 Чаты</b>\n"
            f"Всего: {s['chats_total']} (активных: {s['chats_active']})\n"
            f"Новых за 24 ч / 7 дн: {s['chats_day']} / {s['chats_week']}\n"
            f"Играли за 7 дн: {s['playing_chats_week']}\n\n"
            "<b>🐊 Игры</b>\n"
            f"Всего: {s['games_total']}, идут сейчас: {s['games_now']}\n"
            f"За 24 ч / 7 дн: {s['games_day']} / {s['games_week']}\n"
            f"Угадано: {s['games_won']} ({win_rate:.1f}% завершённых)\n"
            f"Ведущих: {s['hosts']}, победителей: {s['winners']}\n\n"
            f"<b>🔥 Топ чатов за 7 дн (игры)</b>\n{self._format_top(top_chats)}\n\n"
            f"<b>🏆 Топ игроков (победы)</b>\n{self._format_top(top_winners)}"
        )

    @staticmethod
    def _format_top(rows) -> str:
        if not rows:
            return "пока пусто"
        return "\n".join(
            f"{i}. {escape(row['name'])} — {row['cnt']}"
            for i, row in enumerate(rows, 1)
        )
