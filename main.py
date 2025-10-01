import logging
from datetime import datetime

from fastapi import FastAPI
from tasks import add, app as celery_app


# 設定 logger
logger = logging.getLogger("uvicorn")

app = FastAPI()


@app.get("/")
def read_root():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 讀取根目錄")
    return {"message": "Hello World"}

@app.post("/task/{x}/{y}")
def create_task(x: int, y: int):
    task = add.delay(x, y)
    return {"task_id": task.id}


@app.get("/task-status/{task_id}")
def get_task_status(task_id: str):
    task = celery_app.AsyncResult(task_id)

    if task.state == "PENDING":
        return {"status": "pending"}
    elif task.state == "SUCCESS":
        return {"status": "completed", "result": task.result}
    else:
        return {"status": "failed", "error": task.info}
