import os
import threading
import logging
import telebot
from .permissions import Permissions
from .callbacks import CallbackHandler
from .keyboards import ReviewKeyboards

logger = logging.getLogger(__name__)

bot_instance = None

def get_bot() -> telebot.TeleBot:
    global bot_instance
    if not bot_instance:
        token = os.getenv("TELEGRAM_BOT_TOKEN")
        if not token:
            logger.warning("TELEGRAM_BOT_TOKEN not set. Telegram bot will not start.")
            return None
        bot_instance = telebot.TeleBot(token)
        register_handlers(bot_instance)
    return bot_instance

def register_handlers(bot: telebot.TeleBot):
    @bot.callback_query_handler(func=lambda call: True)
    def callback_query(call):
        user_id = call.from_user.id
        username = call.from_user.username or str(user_id)
        
        if not Permissions.is_authorized(user_id):
            bot.answer_callback_query(call.id, "You are not authorized to perform this action.")
            logger.warning(f"Unauthorized callback attempt from {username} ({user_id})")
            return
            
        data_parts = call.data.split(":")
        if len(data_parts) != 2:
            bot.answer_callback_query(call.id, "Invalid callback data.")
            return
            
        action, job_id = data_parts[0], data_parts[1]
        
        # Execute logic
        response_msg = CallbackHandler.handle_callback(action, job_id, user_id, username)
        
        # Answer Telegram UI
        bot.answer_callback_query(call.id, response_msg)
        
        # Optionally update the message text to show it was actioned
        try:
            bot.edit_message_reply_markup(chat_id=call.message.chat.id, message_id=call.message.message_id, reply_markup=None)
            bot.send_message(call.message.chat.id, f"Action '{action}' processed for job {job_id[:8]}... Result: {response_msg}", reply_to_message_id=call.message.message_id)
        except Exception as e:
            logger.error(f"Failed to update UI: {e}")

def start_bot_polling():
    bot = get_bot()
    if bot:
        logger.info("Starting Telegram Bot Polling thread...")
        thread = threading.Thread(target=bot.infinity_polling, kwargs={"skip_pending": True})
        thread.daemon = True
        thread.start()
