import os
import logging
from src.workflow.jobs import JobRepository
from .bot import get_bot
from .keyboards import ReviewKeyboards

logger = logging.getLogger(__name__)

class TelegramSender:
    @staticmethod
    def send_review_package(job_id: str) -> bool:
        bot = get_bot()
        chat_id = os.getenv("ALLOWED_TELEGRAM_CHAT_ID")
        
        if not bot or not chat_id:
            logger.warning("Telegram Bot or Chat ID not configured. Skipping review package.")
            return False
            
        repo = JobRepository()
        job = repo.get_job(job_id)
        if not job:
            logger.error(f"Cannot send review package: Job {job_id} not found.")
            return False
            
        video_path = job.data.get("video_path")
        
        # Build caption
        title = "Unknown Lesson"
        qa_feedback = job.data.get("qa_feedback", "N/A")
        
        if "script" in job.data and "title" in job.data["script"]:
            title = job.data["script"]["title"]
            
        caption = (
            f"🎬 *New Video Ready for Review*\n\n"
            f"📚 *Lesson:* {title}\n"
            f"🆔 *Job:* `{job_id}`\n"
            f"📝 *QA Notes:* {qa_feedback}\n\n"
            f"Please review the attached video."
        )
        
        keyboard = ReviewKeyboards.get_review_keyboard(job_id)
        
        try:
            if video_path and os.path.exists(video_path):
                with open(video_path, 'rb') as video:
                    bot.send_video(
                        chat_id=chat_id,
                        video=video,
                        caption=caption,
                        parse_mode="Markdown",
                        reply_markup=keyboard
                    )
            else:
                # Send text only if video is missing
                bot.send_message(
                    chat_id=chat_id,
                    text=f"[Missing Video File]\n\n{caption}",
                    parse_mode="Markdown",
                    reply_markup=keyboard
                )
            return True
        except Exception as e:
            logger.error(f"Failed to send Telegram package: {e}")
            return False
