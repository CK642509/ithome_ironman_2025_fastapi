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
    "task_123": {"status": "processing", "progress": 20}
}

@app.get("/task/{task_id}/status")
async def get_task_status(task_id: str):
    """
    使用長輪詢來獲取任務狀態
    """
    # 實際應用中，這裡會查詢資料庫或 Redis
    current_progress = tasks_status.get(task_id, {}).get("progress", 0)

    # 如果進度還沒到 100，就等待
    while current_progress < 100:
        # 讓出執行權，每 0.5 秒檢查一次狀態
        # 這可以避免 CPU 空轉，並允許伺服器處理其他請求
        await asyncio.sleep(0.5) 
        
        # 重新從某處獲取任務進度
        # 在這個範例中，我們需要另一個 API 來更新進度
        current_progress = tasks_status.get(task_id, {}).get("progress", 0)

    return {"status": "completed", "progress": 100}

# 另外需要一個 API 來模擬更新任務進度
@app.put("/task/{task_id}/progress")
async def update_task_progress(task_id: str, progress: int):
    if task_id in tasks_status:
        tasks_status[task_id]["progress"] = progress
        return {"message": f"Task {task_id} progress updated to {progress}%"}
    return {"message": "Task not found"}
