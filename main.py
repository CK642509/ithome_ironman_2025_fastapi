import logging
import time
from datetime import datetime

from fastapi import FastAPI
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

from contextlib import asynccontextmanager
from threading import Thread, Event

# 設定 logger
logger = logging.getLogger("uvicorn")

worker_thread = None

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     global worker_thread
    
#     # 啟動背景任務
#     worker_thread = Thread(target=problematic_worker)
#     worker_thread.start()
    
#     yield
    
#     # 關閉時等待執行緒結束
#     worker_thread.join()  # 危險！會永遠等待下去

# app = FastAPI(lifespan=lifespan)
app = FastAPI()


@app.get("/")
def read_root():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 讀取根目錄")
    return {"message": "Hello World"}


def better_worker(stop_event: Event):
    """改良的 worker - 可以被停止"""
    while not stop_event.is_set():  # 檢查停止信號
        time.sleep(1)
        logger.info("執行中...")
    logger.info("Worker 收到停止信號，正在退出...")

@app.post("/start-better-task")
def start_better_task():
    """更好的解決方案：可控制的執行緒"""
    
    # 為每個任務建立獨立的停止事件
    task_stop_event = Event()
    
    worker_thread = Thread(target=better_worker, args=(task_stop_event,), daemon=True)
    worker_thread.start()
    
    # 等待 3 秒，如果還在執行就發送停止信號
    worker_thread.join(timeout=3)
    
    if worker_thread.is_alive():
        logger.info("任務執行超時，發送停止信號...")
        task_stop_event.set()  # 發送停止信號給這個特定的任務
        worker_thread.join(timeout=1)  # 再等 1 秒讓執行緒優雅退出
        
        if worker_thread.is_alive():
            logger.warning("執行緒未能在時限內停止，但已設為 daemon 執行緒")
            return {"message": "任務已發送停止信號，但可能仍在背景執行", "status": "force_stopped"}
        
    return {"message": "任務處理完成", "status": "success"}

