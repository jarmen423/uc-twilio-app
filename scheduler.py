"""APScheduler configuration for daily SMS prompts.

Manages background job scheduling for the health tracker.
"""

import logging
from typing import Optional

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from flask import Flask

from config import get_config
from sms.twilio_client import get_twilio_client

logger = logging.getLogger(__name__)

# Global scheduler instance
_scheduler: Optional[BackgroundScheduler] = None


def send_daily_prompt_job() -> None:
    """Job function to send the daily symptom check prompt.
    
    This is called by APScheduler at the configured time each day.
    """
    logger.info("Executing daily prompt job")
    try:
        client = get_twilio_client()
        success = client.send_daily_prompt()
        if success:
            logger.info("Daily prompt sent successfully")
        else:
            logger.error("Failed to send daily prompt")
    except Exception as e:
        logger.error(f"Error in daily prompt job: {e}")


def init_scheduler(app: Optional[Flask] = None) -> BackgroundScheduler:
    """Initialize and start the APScheduler.
    
    Args:
        app: Optional Flask app for context (not currently used).
        
    Returns:
        The configured BackgroundScheduler instance.
    """
    global _scheduler
    
    if _scheduler is not None:
        logger.warning("Scheduler already initialized")
        return _scheduler
    
    config = get_config()
    
    # Create scheduler
    _scheduler = BackgroundScheduler(
        timezone=config.scheduler.timezone,
        job_defaults={
            "coalesce": True,  # Combine missed runs
            "max_instances": 1,
        }
    )
    
    # Add daily prompt job
    trigger = CronTrigger(
        hour=config.scheduler.prompt_hour,
        minute=config.scheduler.prompt_minute,
        timezone=config.scheduler.timezone,
    )
    
    _scheduler.add_job(
        send_daily_prompt_job,
        trigger=trigger,
        id="daily_prompt",
        name="Daily Symptom Prompt",
        replace_existing=True,
    )
    
    # Start the scheduler
    _scheduler.start()
    
    logger.info(
        f"Scheduler started. Daily prompt scheduled at "
        f"{config.scheduler.prompt_hour:02d}:{config.scheduler.prompt_minute:02d} "
        f"({config.scheduler.timezone})"
    )
    
    return _scheduler


def get_scheduler() -> Optional[BackgroundScheduler]:
    """Get the current scheduler instance.
    
    Returns:
        The scheduler instance, or None if not initialized.
    """
    return _scheduler


def shutdown_scheduler() -> None:
    """Gracefully shutdown the scheduler."""
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None
        logger.info("Scheduler shutdown complete")
