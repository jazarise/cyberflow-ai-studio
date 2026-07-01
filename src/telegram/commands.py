import logging
from telegram import Update
from telegram.ext import ContextTypes
from .config import config

logger = logging.getLogger(__name__)

def is_authorized(user_id: int) -> bool:
    return user_id in config.authorized_users

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id):
        logger.warning(f"Unauthorized access attempt by user {update.message.from_user.id}")
        return
        
    help_text = (
        "Welcome to CyberFlow AI Studio.\n"
        "Commands:\n"
        "/status - View active jobs\n"
        "/generate - Manually trigger generation\n"
        "/publish - Manually trigger publishing\n"
        "/retry <job_id> - Retry a failed job\n"
        "/skip - Skip current lesson\n"
        "/regenerate <video|all> <job_id> - Regenerate content"
    )
    await update.message.reply_text(help_text)
    
async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id):
        return
        
    from .state import state_manager
    jobs = state_manager.get_all_jobs()
    if not jobs:
        await update.message.reply_text("No active jobs.")
        return
        
    status_text = "\n".join([f"Lesson {k}: {v.value}" for k, v in jobs.items()])
    await update.message.reply_text(f"Current Jobs:\n{status_text}")

async def generate_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id): return
    from src.workflow.events import event_bus, Event, EventType
    event_bus.emit(Event(event_type=EventType.MANUAL_GENERATE_REQUESTED, payload={"source": "telegram"}))
    await update.message.reply_text("Manual generation triggered.")

async def publish_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id): return
    from src.workflow.events import event_bus, Event, EventType
    event_bus.emit(Event(event_type=EventType.MANUAL_PUBLISH_REQUESTED, payload={"source": "telegram"}))
    await update.message.reply_text("Manual publish triggered.")

async def retry_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id): return
    if not context.args:
        await update.message.reply_text("Please provide a job_id. Usage: /retry <job_id>")
        return
    job_id = context.args[0]
    from src.workflow.events import event_bus, Event, EventType
    event_bus.emit(Event(event_type=EventType.MANUAL_RETRY_REQUESTED, job_id=job_id, payload={"source": "telegram"}))
    await update.message.reply_text(f"Retry triggered for job {job_id}.")

async def skip_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id): return
    from src.workflow.events import event_bus, Event, EventType
    event_bus.emit(Event(event_type=EventType.MANUAL_SKIP_REQUESTED, payload={"source": "telegram"}))
    await update.message.reply_text("Skip command triggered.")

async def regenerate_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_authorized(update.message.from_user.id): return
    if len(context.args) < 2:
        await update.message.reply_text("Usage: /regenerate <video|all> <job_id>")
        return
    scope, job_id = context.args[0], context.args[1]
    from src.workflow.events import event_bus, Event, EventType
    event_bus.emit(Event(event_type=EventType.MANUAL_REGENERATE_REQUESTED, job_id=job_id, payload={"scope": scope, "source": "telegram"}))
    await update.message.reply_text(f"Regenerate ({scope}) triggered for job {job_id}.")
