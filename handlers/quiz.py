from html import escape

from aiogram import Bot, Router
from aiogram.types import PollAnswer, User

from config import GROUP_ID
from keyboards import approve_kb
from questions import QUESTIONS
from storage import sessions

router = Router()
TOTAL = len(QUESTIONS)


async def start_quiz(bot: Bot, user: User, name: str):
    sessions[user.id] = {
        "name": name,
        "username": user.username,
        "index": 0,
        "correct": 0,
        "wrong": 0,
        "poll_id": None,
    }
    await send_question(bot, user.id)


async def send_question(bot: Bot, user_id: int):
    s = sessions[user_id]
    question, options, correct_id = QUESTIONS[s["index"]]

    msg = await bot.send_poll(
        chat_id=user_id,
        question=f"{s['index'] + 1}/{TOTAL}. {question}",
        options=options,
        type="quiz",
        correct_option_id=correct_id,
        is_anonymous=False,
    )
    s["poll_id"] = msg.poll.id


@router.poll_answer()
async def on_poll_answer(answer: PollAnswer, bot: Bot):
    user_id = answer.user.id
    s = sessions.get(user_id)
    if not s or s["poll_id"] != answer.poll_id:
        return

    _, _, correct_id = QUESTIONS[s["index"]]
    if answer.option_ids and answer.option_ids[0] == correct_id:
        s["correct"] += 1
    else:
        s["wrong"] += 1

    s["index"] += 1
    if s["index"] < TOTAL:
        await send_question(bot, user_id)
    else:
        await finish_quiz(bot, user_id)


async def finish_quiz(bot: Bot, user_id: int):
    s = sessions.pop(user_id)
    correct, wrong = s["correct"], s["wrong"]
    percent_ok = round(correct / TOTAL * 100, 1)
    percent_bad = round(wrong / TOTAL * 100, 1)
    name = escape(s["name"])

    # 1) Foydalanuvchiga natija
    await bot.send_message(
        user_id,
        "🏁 <b>Quiz yakunlandi!</b>\n\n"
        f"👤 Ism: <b>{name}</b>\n"
        f"✅ To'g'ri: <b>{correct}</b> ({percent_ok}%)\n"
        f"❌ Noto'g'ri: <b>{wrong}</b> ({percent_bad}%)\n\n"
        "Natijangiz adminlarga yuborildi. Qayta topshirish uchun /start bosing.",
    )

    # 2) Guruhga natija
    if s["username"]:
        contact = f"@{s['username']}"
    else:
        contact = f"<a href='tg://user?id={user_id}'>profil</a>"

    await bot.send_message(
        GROUP_ID,
        "📝 <b>Yangi quiz natijasi</b>\n\n"
        f"👤 Ism: <b>{name}</b>\n"
        f"🔗 Telegram: {contact}\n"
        f"🆔 ID: <code>{user_id}</code>\n\n"
        f"✅ To'g'ri: <b>{correct}</b> ({percent_ok}%)\n"
        f"❌ Noto'g'ri: <b>{wrong}</b> ({percent_bad}%)",
        reply_markup=approve_kb(user_id),
    )