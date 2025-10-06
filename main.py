import logging
import asyncio
from datetime import datetime

from fastapi import FastAPI, WebSocket, BackgroundTasks


# 設定 logger
logger = logging.getLogger("uvicorn")


app = FastAPI()


class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except Exception:
                pass


manager = ConnectionManager()


# 背景任務函數
async def run_background_task(task_id: str):
    """執行背景任務：每秒完成 10%，共 10 秒"""
    for progress in range(10, 110, 10):  # 10, 20, 30, ... 100
        await asyncio.sleep(1)  # 等待 1 秒
        
        # 透過 WebSocket 廣播進度
        message = f"任務 {task_id} 進度: {progress}%"
        await manager.broadcast(message)
        
        logger.info(message)
    
    # 任務完成通知
    completion_message = f"任務 {task_id} 已完成！"
    await manager.broadcast(completion_message)
    logger.info(completion_message)


@app.get("/")
def read_root():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 讀取根目錄")
    return {"message": "背景任務 API 服務"}


@app.post("/start-task")
async def start_task(background_tasks: BackgroundTasks):
    """啟動背景任務並回傳任務 ID"""
    task_id = "TASK-001"  # 固定任務 ID
    
    # 使用 FastAPI BackgroundTasks 啟動背景任務
    background_tasks.add_task(run_background_task, task_id)
    
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 啟動背景任務: {task_id}")
    
    return {"task_id": task_id, "message": "背景任務已啟動"}


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket 端點，用於接收任務進度更新"""
    await websocket.accept()
    while True:
        data = await websocket.receive_text()
        await websocket.send_text(f"Message text was: {data}")
    # await manager.connect(websocket)
    # try:
    #     await websocket.send_text("WebSocket 連線已建立，等待任務進度更新...")
        
    #     # 保持連線
    #     while True:
    #         await websocket.receive_text()
    # except Exception:
    #     manager.disconnect(websocket)
