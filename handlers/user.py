from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from states.game import CustomWord
import html

from data.ru import GAME_STARTED_TEXT, GAME_TEXT, WELCOME_TEXT
from filters.check import SplitCheck, UserCheck
from keyboards.game import become_host_kb
from keyboards.lobby import start_menu
from keyboards.game import word_menu
from services.game_service import GameContext, GameService

router = Router()


@router.message(Command('start'), UserCheck())
async def start_handler(
        message: Message,
        game_service: GameService,
        state: FSMContext
):
    if message.chat.type == "private":
        args = message.text.split(maxsplit=1)

        if len(args) > 1 and args[1].startswith("custom_word_"):
            if message.from_user is None:
                return

            try:
                game_id = int(args[1].removeprefix("custom_word_"))
            except ValueError:
                await message.answer("Некорректная ссылка!")
                return

            is_host = await game_service.can_set_custom_word(
                game_id=game_id,
                user_id=message.from_user.id
            )

            if not is_host:
                await message.answer("Ты не являешься ведущим этой игры!")
                return

            await state.update_data(game_id=game_id)
            await state.set_state(CustomWord.waiting)

            await message.answer("✍️ Напиши своё слово:")
            return

        assert message.bot is not None
        bot_info = await message.bot.get_me()

        await message.answer(
            WELCOME_TEXT,
            reply_markup=start_menu(bot_info.username))  # type: ignore
        return

    assert message.from_user is not None
    ctx = GameContext(
        chat_id=message.chat.id,
        host_id=message.from_user.id
    )

    game_id = await game_service.start_game(ctx)

    if game_id is None:
        await message.answer(GAME_STARTED_TEXT)
    else:
        assert message.bot is not None
        bot_info = await message.bot.get_me()
        name = (
            f'<a href="tg://user?id={message.from_user.id}">'
            f'{html.escape(message.from_user.first_name)}</a>'
        )
        text = GAME_TEXT.format(name=name)
        await message.answer(
            text,
            reply_markup=word_menu(game_id, bot_info.username))


@router.message(CustomWord.waiting, F.text, F.chat.type == "private")
async def custom_word_handler(
        message: Message,
        game_service: GameService,
        state: FSMContext
):
    if message.from_user is None or message.text is None:
        return

    word = message.text.strip()

    if not word or len(word) > 20:
        await message.answer("Слово должно содержать от 1 до 20 символов!")
        return

    data = await state.get_data()
    game_id = data.get("game_id")

    if game_id is None:
        await state.clear()
        return

    success = await game_service.set_custom_word(
        game_id=game_id,
        user_id=message.from_user.id,
        word=word
    )

    await state.clear()

    if not success:
        await message.answer("Не удалось установить слово. Возможно, игра уже завершена.")
        return

    await message.answer(f"✅ Твоё слово «{word}» установлено!")


@router.callback_query(F.data.startswith('word:'), SplitCheck())
async def word_handler(
        callback: CallbackQuery,
        game_service: GameService
):
    if not isinstance(callback.message, Message):
        return

    assert callback.data is not None
    _, action, game_id = callback.data.split(':')

    if not game_id.isdigit():
        await callback.answer("Некорректный ID игры!", show_alert=True)
        return

    context = GameContext(
        chat_id=callback.message.chat.id,
        host_id=callback.from_user.id
    )

    result = await game_service.word_action(
        context=context,
        game_id=int(game_id),
        action=action
    )

    await callback.answer(result.text, show_alert=True)


@router.callback_query(F.data.startswith("become_host:"), SplitCheck())
async def become_host_handler(
        callback: CallbackQuery,
        game_service: GameService
):
    if not isinstance(callback.message, Message):
        return

    assert callback.data is not None
    game_id = int(callback.data.split(":")[1])

    host_name = (
        f'<a href="tg://user?id={callback.from_user.id}">'
        f'{html.escape(callback.from_user.first_name)}</a>'
    )

    result = await game_service.become_host(
        game_id=game_id,
        chat_id=callback.message.chat.id,
        user_id=callback.from_user.id,
        message_date=callback.message.date,
        host_name=host_name
    )

    if not result.success:
        await callback.answer(result.text, show_alert=True)
        return

    assert callback.bot is not None
    bot_info = await callback.bot.get_me()

    await callback.message.edit_reply_markup(reply_markup=None)

    await callback.message.answer(
        result.text,
        reply_markup=word_menu(result.game_id, bot_info.username)  # type: ignore
    )

    await callback.answer()


@router.message(Command("stop"), UserCheck())
async def stop_game_handler(
    message: Message,
    game_service: GameService
):
    assert message.from_user is not None
    result = await game_service.stop_game(
        chat_id=message.chat.id,
        user_id=message.from_user.id
    )

    await message.answer(result.text)


@router.message(F.text, F.chat.type.in_({"group", "supergroup"}))
async def guess_word_handler(
        message: Message,
        game_service: GameService
):
    if message.from_user is None or message.text is None:
        return

    result = await game_service.check_word(
        chat_id=message.chat.id,
        user_id=message.from_user.id,
        full_name=message.from_user.full_name,
        answer=message.text
    )

    if result:
        await message.answer(
            result.text,
            reply_markup=become_host_kb(result.game_id)
        )
