import logging
import time
from datetime import datetime

from fastapi import FastAPI
import threading


# 設定 logger
logger = logging.getLogger("uvicorn")

app = FastAPI()


@app.get("/")
def read_root():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 讀取根目錄")
    return {"message": "Hello World"}

def long_running_task_with_error():
    """
    一個耗時且會在 2 秒後失敗的同步任務。
    這個函數將在一個獨立的執行緒中運行。
    """
    print("子執行緒任務：開始執行...")
    time.sleep(2)
    print("子執行緒任務：任務即將發生錯誤！")
    # 這裡我們故意引發一個未被處理的例外
    raise ValueError("一個意料之外的錯誤發生了！")

@app.get("/start-task")
async def start_task():
    """
    這個 API 會啟動一個背景任務。
    任務會在一個新的執行緒中運行，並在 2 秒後崩潰。
    """
    print("主執行緒：收到 API 請求，準備建立並啟動新的執行緒。")
    
    # 建立一個新的執行緒來執行我們的耗時任務
    # 我們將它設置為 daemon thread，但這在這個範例中不會解決根本問題
    thread = threading.Thread(target=long_running_task_with_error)
    thread.start()
    
    return {"message": "任務已在背景啟動。它將在 2 秒後於其執行緒中崩潰。"}
