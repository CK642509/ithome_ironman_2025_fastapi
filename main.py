import asyncio
import logging
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


# 設定 logger
logger = logging.getLogger("uvicorn")

app = FastAPI()


@app.get("/")
def read_root():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 讀取根目錄")
    return {"message": "Hello World"}

# 模擬一個任務狀態的資料庫或快取
tasks_status = {
    "task_123": {"event": asyncio.Event(), "progress": 20}
}

@app.get("/task/{task_id}/status")
async def get_task_status(task_id: str):
    """
    使用長輪詢來獲取任務狀態
    """
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 獲取任務 {task_id} 狀態")
    try:
        # 等待任務完成的事件，設定超時時間為 30 秒
        await asyncio.wait_for(tasks_status[task_id]["event"].wait(), timeout=30.0)
    except asyncio.TimeoutError:
        # 實際應用中，這裡會查詢資料庫或 Redis
        current_progress = tasks_status.get(task_id, {}).get("progress", 0)

        # 超時後返回當前進度
        return {"status": "processing", "progress": current_progress}

    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 獲取任務 {task_id} 狀態為完成")
    return {"status": "completed", "progress": 100}

# 另外需要一個 API 來模擬更新任務進度
@app.put("/task/{task_id}/progress")
async def update_task_progress(task_id: str, progress: int):
    if task_id in tasks_status:
        tasks_status[task_id]["progress"] = progress
        if progress == 100:
            current_time = datetime.now().strftime("%H:%M:%S")
            logger.info(f"[{current_time}] 任務 {task_id} 已完成")
            tasks_status[task_id]["event"].set()
        return {"message": f"Task {task_id} progress updated to {progress}%"}
    return {"message": "Task not found"}
