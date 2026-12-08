from aiogram.fsm.state import State, StatesGroup


class CustomWord(StatesGroup):
    waiting = State()
