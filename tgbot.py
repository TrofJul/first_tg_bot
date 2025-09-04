#!/usr/bin/env python3
import os
import logging
from collections import defaultdict, deque
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env
load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes


if not TELEGRAM_TOKEN or not OPENAI_API_KEY:
    raise ValueError("TELEGRAM_TOKEN and OPENAI_API_KEY must be set in .env file")

# Configure OpenAI

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# In-memory storage for chat histories: keep last 10 messages per chat
chat_histories = defaultdict(lambda: deque(maxlen=10))

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle incoming text messages, forward them to OpenAI ChatCompletion,
    and reply back to the user. Maintains a 10-message context.
    """
    chat_id = update.effective_chat.id
    user_text = update.message.text

    # Append user message to history
    history = chat_histories[chat_id]
    history.append({"role": "user", "content": user_text})

    try:
        # Call OpenAI Chat API
        response = client.chat.completions.create(model="gpt-4o",
        messages=list(history))
    except Exception as e:
        logger.error("OpenAI API call failed: %s", e)
        await update.message.reply_text("Извините, произошла ошибка при запросе к OpenAI.")
        return

    # Extract assistant reply
    assistant_message = response.choices[0].message.content.strip()

    # Append assistant message to history
    history.append({"role": "assistant", "content": assistant_message})

    # Send reply
    await update.message.reply_text(assistant_message)


def main():
    # Build the Telegram application
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    # Register handler for text messages (excluding commands)
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )

    # Start the bot with long polling (synchronous)
    logger.info("Starting Telegram bot...")
    app.run_polling()


if __name__ == "__main__":
    main()

# Usage:
# 1. Create a file named .env in the same directory with the following content:
#    TELEGRAM_TOKEN=your_bot_token_here
#    OPENAI_API_KEY=your_openai_api_key_here
# 2. Install dependencies:
#    pip install python-telegram-bot==20.7 openai python-dotenv
# 3. Run:
#    python tgass.py