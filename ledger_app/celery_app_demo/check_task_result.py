# File for learning purposes - not really used in production

from celery.result import AsyncResult
from tasks import celery_app

task_id = "4212efa7-0863-457f-9b1a-93269a2cd510"
result = AsyncResult(task_id, app=celery_app)

print("State:", result.state)
print("Ready?:", result.ready())
if result.ready():
    print("Result:", result.get(timeout=5))
else:
    print("Task not ready yet")