from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery

from keyboards import subscription_kb
from states import Form
from storage import sessions
from utils.subscription import get_unsubscribed
from handlers.quiz import start_quiz

router = Router()


async def ask_name(message: Message, state: FSMContext):
    await state.set_state(Form.name)
    await message.answer("Ismingizni kiriting (ism va familiya):")


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    sessions.pop(message.from_user.id, None)

    not_subscribed = await get_unsubscribed(message.bot, message.from_user.id)
    if not_subscribed:
        await message.answer(
            "Botdan foydalanish uchun quyidagi kanallarga obuna bo'ling, "
            "so'ng <b>Tekshirish</b> tugmasini bosing 👇",
            reply_markup=subscription_kb(),
        )
        return

    await ask_name(message, state)


@router.callback_query(F.data == "check_sub")
async def check_sub(call: CallbackQuery, state: FSMContext):
    not_subscribed = await get_unsubscribed(call.bot, call.from_user.id)
    if not_subscribed:
        await call.answer("❌ Hali hamma kanallarga obuna bo'lmadingiz!", show_alert=True)
        return

    await call.message.delete()
    await call.message.answer("✅ Obuna tasdiqlandi!")
    await ask_name(call.message, state)


@router.message(Form.name, F.text)
async def get_name(message: Message, state: FSMContext):
    name = message.text.strip()
    if len(name) < 2 or len(name) > 50:
        await message.answer("Iltimos, to'g'ri ism kiriting (2-50 belgi).")
        return

    await state.clear()
    await message.answer(
        f"Rahmat, <b>{name}</b>! 🎯\n"
        "Quiz boshlanadi: 30 ta savol, A2 daraja. Omad!"
    )
    await start_quiz(message.bot, message.from_user, name)