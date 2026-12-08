import random
from pathlib import Path

WORDS_PATH = Path("data/words.txt")


def load_words() -> list[str]:
    with WORDS_PATH.open(encoding="utf-8") as file:
        return [word.strip() for word in file if word.strip()]


WORDS = load_words()


def get_random_word() -> str:
    return random.choice(WORDS)
