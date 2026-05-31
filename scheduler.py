"""
Always-on process — run this on your VPS to keep everything alive.

  python scheduler.py

What it does:
  - Starts APScheduler → fires monitor.check_and_kill() every night at MONITOR_HOUR:MONITOR_MINUTE
  - Starts Flask on FLASK_PORT → receives Slack button clicks (APPROVE / REQUEST CHANGES)
"""

import logging
import sys

from apscheduler.schedulers.background import BackgroundScheduler

import config
import db
from modules.monitor import check_and_kill
from modules.slack import run_flask

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s — %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)

logger = logging.getLogger(__name__)


def main():
    db.init_db()

    scheduler = BackgroundScheduler(timezone="Asia/Kolkata")
    scheduler.add_job(
        check_and_kill,
        trigger="cron",
        hour=config.MONITOR_HOUR,
        minute=config.MONITOR_MINUTE,
        id="nightly_monitor",
        replace_existing=True,
    )
    scheduler.start()
    logger.info(
        f"Scheduler started — nightly monitor fires at "
        f"{config.MONITOR_HOUR}:{config.MONITOR_MINUTE:02d} IST"
    )

    logger.info(f"Starting Flask webhook server on port {config.FLASK_PORT}")
    logger.info(f"Set your Slack Interactivity Request URL to: http://<your-vps-ip>:{config.FLASK_PORT}/slack/actions")
    logger.info(f"Set your Slack Modal Submission URL to:      http://<your-vps-ip>:{config.FLASK_PORT}/slack/modals")

    # Flask runs in the main thread (blocking)
    run_flask()


if __name__ == "__main__":
    main()
