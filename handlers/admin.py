from aiogram import Router, F
from aiogram.types import CallbackQuery

from config import GROUP_ID

router = Router()


@router.callback_query(F.data.startswith("approve:"))
async def approve_result(call: CallbackQuery):
    member = await call.bot.get_chat_member(GROUP_ID, call.from_user.id)
    if member.status not in ("administrator", "creator"):
        await call.answer("⛔ Faqat adminlar tasdiqlay oladi!", show_alert=True)
        return

    new_text = call.message.html_text + "\n\n✅ <b>Tasdiqlangan</b>"
    await call.message.edit_text(new_text, reply_markup=None)
    await call.answer("Tasdiqlandi ✅")