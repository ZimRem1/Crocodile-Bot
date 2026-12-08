from database.repositories.chat import ChatRepository


class ChatService:
    def __init__(self, repository: ChatRepository):
        self.repository = repository

    async def save_chat(self, chat_id: int, title: str, username: str | None = None):
        await self.repository.add_chat(
            chat_id=chat_id,
            title=title,
            username=username
        )

    async def deactivate_chat(self, chat_id: int):
        await self.repository.deactivate_chat(chat_id)
