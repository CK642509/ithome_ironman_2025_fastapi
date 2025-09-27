import logging
import time
from datetime import datetime

from fastapi import BackgroundTasks, FastAPI

# 設定 logger
logger = logging.getLogger("uvicorn")

app = FastAPI()


@app.get("/")
def read_root():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 讀取根目錄")
    return {"message": "Hello World"}


def write_log(message: str):
    """一個模擬寫入日誌的慢速函式"""
    time.sleep(5)  # 模擬 I/O 延遲
    with open("log.txt", mode="a", encoding="utf-8") as log_file:
        log_file.write(message)
        current_time = datetime.now().strftime("%H:%M:%S")
        logger.info(f"[{current_time}] 任務完成: {message.strip()}")

@app.post("/send-notification/{email}")
def send_notification(email: str, background_tasks: BackgroundTasks):
    message = f"通知信已發送給 {email}\n"
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] {message}")
    # 使用 .add_task() 將函式與其參數加入背景任務佇列
    background_tasks.add_task(write_log, message)
    # 這行會立刻回傳，使用者無需等待 5 秒
    return {"message": "正在背景發送通知，請稍候..."}

