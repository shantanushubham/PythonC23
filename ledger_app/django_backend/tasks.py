import logging
import time
import uuid
from celery import Celery
from celery.schedules import crontab
from config.environments.env import get_environment

logger = logging.getLogger(__name__)

env = get_environment()

REDIS_HOST = env.get_redis_host()
REDIS_PORT = env.get_redis_port()
REDIS_PASSWORD = env.get_redis_password()

celery_app = Celery(
    "notofication_consumer",
    broker=f"redis://{REDIS_HOST}:{REDIS_PORT}/0",
    backend=f"redis://{REDIS_HOST}:{REDIS_PORT}/1",
)

# TTL - Time to Live - The time after which the result of the task will be deleted from the result backend
celery_app.conf.result_expires = 60 * 60 * 24  # 24 hours

celery_app.conf.timezone = "UTC"

celery_app.conf.beat_schedule = {
    "reconcile-pending-txns-every-30s": {
        "task": "tasks.reconcile_pending_transactions",
        "schedule": 30.0,
    },
    "daily-ledger-snapshot": {
        "task": "tasks.generate_daily_snapshot",
        "schedule": crontab(hour=0, minute=5),  # At 12:05 AM UTC
    },
}


@celery_app.task
def send_transaction_notification(
    transaction_id: uuid.UUID, email: str, message: str
) -> str:
    time.sleep(5)  # Brevo or SendGrid implementation
    logger.info(
        f"action=send_transaction_notification, transaction_id={transaction_id}, email={email}, status=success"
    )
    return f"{message} || Transaction {transaction_id} notification sent to {email}"


@celery_app.task
def reconcile_pending_transactions() -> str:
    logger.info("action=reconcile_pending_transactions, status=success")
    return "Reconciling pending transactions"


@celery_app.task
def generate_daily_snapshot() -> str:
    logger.info("action=generate_daily_snapshot, status=success")
    return "Generating daily snapshot"
