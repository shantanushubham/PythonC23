from tasks import send_welcome_email

# delay() is used to schedule the task to be executed later
async_result = send_welcome_email.delay("test@example.com")
print("Queued task with ID:", async_result.id)