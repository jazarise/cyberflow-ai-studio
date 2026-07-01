from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

class ReviewKeyboards:
    @staticmethod
    def get_review_keyboard(job_id: str) -> InlineKeyboardMarkup:
        keyboard = InlineKeyboardMarkup()
        
        # Max payload size is 64 bytes. 
        # Action is e.g. "approve:" (8 bytes) + uuid (36 bytes) = 44 bytes. Safe!
        btn_approve = InlineKeyboardButton("✅ Approve & Publish", callback_data=f"approve:{job_id}")
        btn_reject = InlineKeyboardButton("❌ Reject", callback_data=f"reject:{job_id}")
        btn_regen = InlineKeyboardButton("🔄 Regenerate Script", callback_data=f"regenerate:{job_id}")
        btn_render = InlineKeyboardButton("🎬 Re-render", callback_data=f"rerender:{job_id}")
        btn_cancel = InlineKeyboardButton("🚫 Cancel Job", callback_data=f"cancel:{job_id}")
        
        keyboard.row(btn_approve, btn_reject)
        keyboard.row(btn_regen, btn_render)
        keyboard.row(btn_cancel)
        
        return keyboard
