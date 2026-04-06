import asyncio
import discord
from aiogram import Bot, Dispatcher, types
from aiogram.enums import ParseMode

# --- КОНФИГУРАЦИЯ ---
# 1. Получи новые токены! Старые из чата больше не используй.
TELEGRAM_TOKEN = '8626391234:AAEaPGsgxrbEu1rfoZUgUBmrPmCh4Ev1qj8'
DISCORD_TOKEN = 'MTQ5MDcyMjYwMzcyMjM0NjY2Nw.GgWxiX.aUqRuRIk3pUcmaGLumOIrPZzCwD3HR3RfcVBio'

# 2. Твои проверенные ID (теперь как чистые числа)
TG_CHAT_ID = -1002485765021
DS_CHANNEL_ID = 1490712256059805768

# Инициализация ботов
tg_bot = Bot(token=TELEGRAM_TOKEN)
dp = Dispatcher()

intents = discord.Intents.default()
intents.message_content = True  # Важно: включи это в Discord Developer Portal
ds_client = discord.Client(intents=intents)

# --- ЛОГИКА: TELEGRAM -> DISCORD ---

@dp.message()
async def handle_tg_message(message: types.Message):
    # Фильтр по ID чата
    if message.chat.id != TG_CHAT_ID:
        return

    try:
        # fetch_channel запрашивает данные напрямую из API, если их нет в кэше
        channel = await ds_client.fetch_channel(DS_CHANNEL_ID)
    except Exception as e:
        print(f"[Ошибка] Не удалось найти канал Discord: {e}")
        return

    user_name = message.from_user.full_name if message.from_user else "User"

    # Пересылка текста
    if message.text:
        await channel.send(f"**[TG] {user_name}:** {message.text}")

    # Пересылка фото (через прямую ссылку из API Telegram)
    elif message.photo:
        photo = message.photo[-1]
        file = await tg_bot.get_file(photo.file_id)
        file_url = f"https://api.telegram.org/file/bot{TELEGRAM_TOKEN}/{file.file_path}"
        caption = message.caption if message.caption else ""
        await channel.send(f"**[TG] {user_name}:** {caption}\n{file_url}")

# --- ЛОГИКА: DISCORD -> TELEGRAM ---

@ds_client.event
async def on_ready():
    print(f'✅ Discord бот онлайн: {ds_client.user}')

@ds_client.event
async def on_message(message):
    # Игнорируем своих ботов и сообщения из других каналов
    if message.author.bot or message.channel.id != DS_CHANNEL_ID:
        return

    author = message.author.display_name
    
    # Отправка текста в TG
    if message.content:
        await tg_bot.send_message(
            TG_CHAT_ID, 
            f"<b>[DS] {author}:</b> {message.content}", 
            parse_mode=ParseMode.HTML
        )

    # Отправка вложений (картинки/видео) в TG
    if message.attachments:
        for attachment in message.attachments:
            f_name = attachment.filename.lower()
            if any(f_name.endswith(ext) for ext in ['.png', '.jpg', '.jpeg', '.webp']):
                await tg_bot.send_photo(TG_CHAT_ID, attachment.url, caption=f"[DS] {author}")
            elif any(f_name.endswith(ext) for ext in ['.mp4', '.mov', '.mkv']):
                await tg_bot.send_video(TG_CHAT_ID, attachment.url, caption=f"[DS] {author}")

# --- ЗАПУСК ОБОИХ БОТОВ ---

async def main():
    print("🚀 Запуск системы пересылки...")
    # asyncio.gather позволяет двум бесконечным циклам работать в одном процессе
    await asyncio.gather(
        dp.start_polling(tg_bot, skip_updates=True),
        ds_client.start(DISCORD_TOKEN)
    )

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("\n🛑 Боты остановлены")
