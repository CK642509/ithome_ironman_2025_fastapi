import asyncio
import logging
import threading
import time
from datetime import datetime

from fastapi import FastAPI
from concurrent.futures import ThreadPoolExecutor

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
    time.sleep(5)  # 模擬 blocking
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

    # 使用 threading 的方式
    result_container = {}

    def thread_worker():
        result_container["result"] = sync_blocking_call("範例任務")

    # 建立並啟動執行緒
    thread = threading.Thread(target=thread_worker)
    thread.start()

    # 等待執行緒完成 (非阻塞方式)
    while thread.is_alive():
        await asyncio.sleep(0.1)  # 讓出控制權給事件循環

    # 主事件循環在等待的 5 秒內是自由的，可以接收其他請求
    return {
        "message": "阻塞任務已在背景執行緒完成",
        "result": result_container["result"],
    }


@app.get("/block-with-threading")
async def run_blocking_task_with_threading():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 接收到請求")

    # 方法一：使用 ThreadPoolExecutor
    with ThreadPoolExecutor() as executor:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            executor, sync_blocking_call, "執行緒池任務"
        )

    return {"message": "使用 ThreadPoolExecutor 完成", "result": result}


@app.get("/block-fire-and-forget")
async def run_blocking_task_fire_and_forget():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 接收到請求")

    # 方法二：使用 threading.Thread（火力全開模式）
    def run_task():
        sync_blocking_call("背景執行緒任務")

    thread = threading.Thread(target=run_task)
    thread.daemon = True  # 主程式結束時，背景執行緒也會跟著結束
    thread.start()

    return {"message": "任務已在背景執行緒啟動，不等待結果"}
