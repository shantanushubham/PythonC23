# Inside this file, we maintian all the tasks that we want to run on the celery using Event Driven Architecture.

import time
from celery import Celery

# create my Celery app instance

celery_app = Celery(
    "demo_app", # name of the application
    broker="redis://localhost:6379/0",  # broker = transports messages from producer to consumer
    backend="redis://localhost:6379/1",  # backend = stores the tasks states, status and results
)

@celery_app.task(
    autoretry_for=(ConnectionError, ZeroDivisionError), # list of exceptions to retry on
    max_retries=3, # max number of retries if the task fails
    retry_backoff=True, # backoff = exponential backoff
    retry_backoff_max=30 # max backoff time in seconds
)
def send_welcome_email(email: str) -> str:
    # Simulating Delay
    time.sleep(20)
    return f"Welcome email sent to {email}"
