import time
import uuid
from celery import Celery

celery_app = Celery(
    "notofication_consumer",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
)


@celery_app.task
def send_transaction_notification(transaction_id: uuid.UUID, email: str, message: str) -> str:
    time.sleep(5)  # Brevo or SendGrid implementation
    return f"{message} || Transaction {transaction_id} notification sent to {email}"
