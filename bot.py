# bot.py
import os
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import Message

TOKEN = "7968122535:AAEupG7vsichl0-Bhis1A4ry-Ty18QdtuVU"

WELCOME_STICKER_FILE_ID = "CAACAgIAAxkBAAEZYbtpNYpq7ITZgqz1I3QZkkKji9qRbwACewsAAi8P8AayZLS40eVepTYE"

# Кому пересылать треки (добавь третий ID сюда, если нужно)
ADMIN_IDS = [1794392900, 1394753930, 6168401996, 2011632986]  # ты и второй диджей

WELCOME_TEXT = (
    "Привет, легенды 9-11 классов!\n"
    "Это ваш личный диджей ботяра на связи👋\n\n"
    "Правила простые:\n"
    "• Присылай трек (только аудио-файл)\n"
    "• Максимум 4 минуты длиной\n"
    "• Максимум 4 трека от одного человека\n"
    "• Вопросы → @Nikolsky_Andrey\n\n"
    "Zаливай свои хиты — сделаем этот год легендарным! 🔥"
)

bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()

# Папка для треков
if not os.path.exists("tracks"):
    os.makedirs("tracks")

# Словарь для хранения количества присланных треков (user_id -> count)
user_track_count = {}


@dp.message(CommandStart())
async def start_command(message: Message):
    await message.answer_sticker(WELCOME_STICKER_FILE_ID)
    await message.answer(WELCOME_TEXT)


@dp.message(lambda message: message.audio)
async def handle_audio(message: Message):
    user_id = message.from_user.id
    duration = message.audio.duration or 0

    # Проверка лимита по количеству треков
    count = user_track_count.get(user_id, 0)
    if count >= 4:
        await message.reply(
            "🚫 Ты уже прислал максимум — 4 трека!\n"
            "Спасибо за вклад в плейлист! Теперь очередь других 🔥"
        )
        return

    # Проверка длительности
    if duration > 240:
        await message.reply(
            "❌ Трек длиннее 4 минут — не принимаем!\n"
            "Кидай версию покороче (до 4:00)"
        )
        return

    # Увеличиваем счётчик
    user_track_count[user_id] = count + 1

    user = message.from_user

    caption = (
        f"<b>Новый трек в плейлист! ({user_track_count[user_id]}/4)</b>\n\n"
        f"От: <a href='tg://user?id={user.id}'>{user.full_name}</a>\n"
        f"Username: {f'@{user.username}' if user.username else '—'}\n"
        f"Название: {message.audio.title or '—'}\n"
        f"Исполнитель: {message.audio.performer or '—'}\n"
        f"Длительность: {duration // 60}:{duration % 60:02d}\n"
        f"ID пользователя: {user.id}"
    )

    # Пересылаем админам
    for admin_id in ADMIN_IDS:
        try:
            await bot.send_audio(
                chat_id=admin_id,
                audio=message.audio.file_id,
                caption=caption,
                title=message.audio.title,
                performer=message.audio.performer
            )
        except Exception as e:
            print(f"Ошибка отправки админу {admin_id}: {e}")

    # Ответ отправителю
    remaining = 4 - user_track_count[user_id]
    await message.reply(
        f"✅ Трек принят! Это твой {user_track_count[user_id]} из 4\n"
        f"{'' if remaining > 0 else 'Лимит исчерпан — спасибо за музыку!'}\n"
        f"{'Можешь прислать ещё ' + str(remaining) + ' трек(а)' if remaining > 0 else ''} 🔥"
    )

    # Сохраняем файл
    safe_title = "".join(c if c.isalnum() or c in " _-()" else "_" for c in (message.audio.title or "track"))
    filename = f"tracks/{user.id}_{user_track_count[user_id]}_{safe_title[:40]}_{message.audio.file_unique_id}.mp3"
    await bot.download(message.audio.file_id, destination=filename)


# Отклоняем всё, что не аудио
@dp.message()
async def reject_everything_else(message: Message):
    await message.reply(
        "🎧 Только аудио-файлы (музыка)!\n"
        "Видео, голосовухи, текст, фото — не принимаются\n"
        "Пришли настоящий трек — и он попадёт в плейлист вечера!"
    )


async def main():
    print("Бот запущен!")
    print("Лимит: 4 трека на человека, максимум 4 минуты каждый")
    try:
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        print("\nБот остановлен. Спасибо за крутой плейлист!")

if __name__ == "__main__":
    asyncio.run(main())