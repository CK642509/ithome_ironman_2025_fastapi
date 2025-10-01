import time
from celery import Celery

app = Celery(
    "tasks",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0"
)


@app.task
def add(x, y):
    print("Starting a long-running task...")
    time.sleep(10)  # Simulate a long-running task
    print("Task completed.")
    return x + y
