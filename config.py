from dotenv import load_dotenv
import os

# Загрузка переменных из .env
load_dotenv()

TOKEN: str = os.getenv("TOKEN")

ADMIN_ID: list[int] = [1918170457, 810093675]
