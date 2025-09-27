import logging
import time
from datetime import datetime

from fastapi import FastAPI
from starlette.concurrency import run_in_threadpool

# 設定 logger
logger = logging.getLogger("uvicorn")

app = FastAPI()


@app.get("/")
def read_root():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 讀取根目錄")
    return {"message": "Hello World"}


def sync_blocking_call(name: str):
    """一個模擬 CPU 密集或阻塞 I/O 的同步函式"""
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 開始執行阻塞任務 {name}...")
    time.sleep(5) # 模擬 blocking
    result = f"任務 {name} 執行完畢！"
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] {result}")
    return result

@app.get("/block")
async def run_blocking_task():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 接收到請求")

    # 直接呼叫 sync_blocking_call("範例任務") 會阻塞整個伺服器！
    # result = sync_blocking_call("範例任務")

    # 正確的方式是將它交給 thread pool
    result = await run_in_threadpool(sync_blocking_call, name="範例任務")
    # 主事件循環在等待的 5 秒內是自由的，可以接收其他請求
    return {"message": "阻塞任務已在背景執行緒池完成", "result": result}

