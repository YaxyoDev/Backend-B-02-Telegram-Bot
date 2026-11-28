from aiogram import Bot

from config import CHANNELS


async def get_unsubscribed(bot: Bot, user_id: int) -> list[dict]:
    """Foydalanuvchi obuna bo'lmagan kanallar ro'yxatini qaytaradi."""
    result = []
    for ch in CHANNELS:
        try:
            member = await bot.get_chat_member(ch["id"], user_id)
            if member.status in ("left", "kicked"):
                result.append(ch)
        except Exception:
            # bot kanalda admin emas yoki kanal topilmadi
            result.append(ch)
    return result