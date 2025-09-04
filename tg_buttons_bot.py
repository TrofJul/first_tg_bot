#!/usr/bin/env python3
import os
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# Load environment variables from .env
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
if not TELEGRAM_TOKEN:
    raise ValueError("TELEGRAM_TOKEN must be set in .env file")

# Static contact info and mini-app URL (replace with your actual data)
MINI_APP_URL = "ВАШ САЙТ"
CONTACT_INFO = "Телефон: +1-234-567-890\nEmail: info@example.com"
CAT_HISTORY = (
    "Краткая история пород кошек:\n"
    "Первые упоминания о домашних кошках относятся к Древнему Египту (ок. 2000 до н.э.), "
    "где их почитали как священных животных. В Средние века в Европе кошек порой преследовали, "
    "но к XIX веку селекционеры начали выводить породистые линии (сиамская, персидская, "
    "британская короткошерстная и др.). В XX столетии были официально признаны десятки пород, "
    "и сегодня насчитывается более 70 стандартных пород кошек по классификациям FIFe и CFA."
)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Отправляет клавиатуру с тремя кнопками при команде /start
    """
    keyboard = [
        [InlineKeyboardButton("Перейти в мини апп", url=MINI_APP_URL)],
        [InlineKeyboardButton("Показать контакты", callback_data="contacts")],
        [InlineKeyboardButton("История пород кошек", callback_data="history")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Выберите опцию:", reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Обрабатывает нажатия на кнопки и отправляет соответствующий ответ
    """
    query = update.callback_query
    await query.answer()

    if query.data == "contacts":
        await query.edit_message_text(CONTACT_INFO)
    elif query.data == "history":
        await query.edit_message_text(CAT_HISTORY)

def main():
    # Создаём и запускаем приложение бота
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))
    print("Запуск бота... нажмите Ctrl+C для остановки.")
    app.run_polling()

if __name__ == "__main__":
    main()

# Как использовать:
# 1. Создайте файл .env рядом с этим скриптом:
#    TELEGRAM_TOKEN=ваш_токен_бота
# 2. Установите зависимости:
#    pip install python-telegram-bot==20.7 python-dotenv
# 3. Запустите:
#    python simple_menu_bot.py