from database.repositories.user import UserRepository


class UserService:
    def __init__(self, repository: UserRepository):
        self.repository = repository

    async def save_user(self, user_id: int, full_name: str, username: str | None = None):
        await self.repository.add_user(
            user_id=user_id,
            full_name=full_name,
            username=username
        )
