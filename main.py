import asyncio
import os
import json
import shutil
import uuid
from fastapi import FastAPI, UploadFile, File
from starlette.responses import StreamingResponse

from celery.result import AsyncResult
from tasks import process_video_task, app as celery_app # 導入 celery app 實例


tasks = {}

app = FastAPI()


TEMP_DIR = "."  # 或其他適合的暫存目錄

@app.post("/upload")
async def upload_video(file: UploadFile = File(...)):
    task_id = str(uuid.uuid4())
    temp_file_path = os.path.join(TEMP_DIR, f"{task_id}_{file.filename}")

    # 以串流方式將檔案寫入本地
    with open(temp_file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # 異步發布任務到 Celery，並立即獲得 task_id
    task = process_video_task.delay(temp_file_path)
    return {"task_id": task.id}

@app.post("/tasks/{task_id}/cancel")
async def cancel_task(task_id: str):
    # 發送撤銷指令，需要指定 Celery app 實例
    result = AsyncResult(task_id, app=celery_app)
    result.revoke(terminate=True)
    return {"message": "已請求取消任務"}


async def progress_generator(task_id: str):
    """
    一個非同步生成器，用於從 Celery Result Backend 查詢進度並推播。
    """
    # 透過 task_id 取得 AsyncResult 物件，app=celery_app 確保使用正確的 backend 配置
    result = AsyncResult(task_id, app=celery_app)

    while not result.ready():
        # result.ready() 會在任務完成、失敗或被撤銷時返回 True
        
        state = result.state
        progress = 0
        
        # 我們在 Celery Task 中使用 'PROGRESS' 作為自定義的進行中狀態
        if state == 'PROGRESS':
            # result.info 是我們在 update_state 中存入的 meta 字典
            if isinstance(result.info, dict):
                progress = result.info.get('progress', 0)
            else:
                # 任務被 REVOKED 時，result.info 是 TaskRevokedError
                progress = 0
        elif state == 'PENDING':
            # 任務還在佇列中等待被 Worker 領取
            state = 'PENDING'
            progress = 0
        elif state == 'STARTED':
            # 任務已被 Worker 領取，但還未回報進度
            state = 'STARTED'
            progress = 0
        elif state == 'REVOKED':
            # 任務已被撤銷
            state = 'REVOKED'
            progress = 0
        
        # 建立 JSON 格式的回應資料
        response_data = {
            "state": state,
            "progress": progress
        }
        # 遵循 SSE 格式: "data: <json_string>\n\n"
        yield f"data: {json.dumps(response_data)}\n\n"
        
        # 每秒查詢一次狀態，避免過於頻繁地請求 Redis
        await asyncio.sleep(1)

    # 當迴圈結束，代表任務已完成，發送最後一次的最終狀態
    final_state = {
        "state": result.state,
        "progress": 100 if result.successful() else 0,
    }
    
    # 處理不同的最終狀態
    if result.successful():
        final_state["result"] = result.get()
        final_state["progress"] = 100
    elif result.state == 'REVOKED':
        final_state["error"] = "任務已被撤銷"
        final_state["progress"] = 0
    elif result.failed():
        # 檢查 result.info 的類型，避免 TaskRevokedError 錯誤
        if isinstance(result.info, dict):
            final_state["progress"] = result.info.get('progress', 0)
            final_state["error"] = str(result.info)
        else:
            final_state["error"] = str(result.info) if result.info else "任務執行失敗"
    
    yield f"data: {json.dumps(final_state)}\n\n"

# SSE 端點需要修改為從 Celery Result Backend 查詢狀態
@app.get("/progress/{task_id}")
async def get_progress(task_id: str):
    """
    提供 SSE 端點，讓前端可以即時追蹤 Celery 任務的進度。
    """
    # StreamingResponse 會保持連線，並持續調用 progress_generator 來發送資料
    return StreamingResponse(progress_generator(task_id), media_type="text/event-stream")


@app.get("/")
async def root():
    """用於測試服務是否仍在回應"""
    return {"message": "Hello World"}
