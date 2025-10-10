import asyncio
import uuid
from fastapi import BackgroundTasks, FastAPI, UploadFile, File
from starlette.responses import JSONResponse, StreamingResponse


tasks = {}

app = FastAPI()

def process_video_in_memory(task_id: str, video_bytes: bytes):
    """
    模擬影片處理函式，直接操作記憶體中的 bytes。
    """
    total_steps = 100
    
    for i in range(total_steps):
        # 模擬 CPU bound 工作: 進行一些無意義但耗時的計算
        _ = [x**2 for x in range(10_000_000)] 
        tasks[task_id]['progress'] = (i + 1) / total_steps * 100

    tasks[task_id]['status'] = 'completed'
    tasks[task_id]['result'] = b"processed video data..." # 處理結果


@app.post("/upload")
async def upload_video_memory(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    # 將檔案完整讀入記憶體，這一步是記憶體消耗的關鍵點！
    video_contents = await file.read()

    task_id = str(uuid.uuid4())
    tasks[task_id] = {"status": "processing", "progress": 0}

    # 將 bytes 物件傳給背景任務
    background_tasks.add_task(process_video_in_memory, task_id, video_contents)
    
    return JSONResponse(status_code=202, content={"task_id": task_id})

async def progress_generator(task_id: str):
    while task_id in tasks and tasks[task_id]['status'] != 'completed':
        progress = tasks[task_id].get('progress', 0)
        yield f"data: {{ \"progress\": {progress:.2f} }}\n\n"
        await asyncio.sleep(1)
    yield "data: {{ \"progress\": 100.00, \"status\": \"completed\" }}\n\n"

@app.get("/progress/{task_id}")
async def get_progress(task_id: str):
    return StreamingResponse(progress_generator(task_id), media_type="text/event-stream")

@app.get("/")
async def root():
    """ 用於測試服務是否仍在回應 """
    return {"message": "Hello World"}
