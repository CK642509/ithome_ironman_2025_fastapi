import time
from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import StreamingResponse, HTMLResponse

app = FastAPI()

# 任務狀態存儲
task_progress = {"task_001": 0}
task_completed = {"task_001": False}

def background_task(task_id: str):
    """背景任務：每秒完成10%，共10秒"""
    for i in range(1, 11):
        time.sleep(1)
        task_progress[task_id] = i * 10
        if i == 10:
            task_completed[task_id] = True

@app.post("/start-task")
async def start_task(background_tasks: BackgroundTasks):
    """啟動背景任務"""
    task_id = "task_001"
    task_progress[task_id] = 0
    task_completed[task_id] = False
    background_tasks.add_task(background_task, task_id)
    return {"task_id": task_id, "message": "任務已啟動"}

def progress_stream():
    """SSE 進度推送"""
    task_id = "task_001"
    while not task_completed[task_id]:
        progress = task_progress[task_id]
        yield f"data: {{\"progress\": {progress}, \"task_id\": \"{task_id}\"}}\n\n"
        time.sleep(0.5)  # 每0.5秒檢查一次
    # 最終完成訊息
    yield f"data: {{\"progress\": 100, \"task_id\": \"{task_id}\", \"completed\": true}}\n\n"

@app.get("/progress")
async def get_progress():
    """SSE 進度端點"""
    return StreamingResponse(progress_stream(), media_type="text/event-stream")

@app.get("/demo", response_class=HTMLResponse)
async def demo_page():
    """演示頁面"""
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head><title>背景任務進度</title></head>
    <body>
        <h1>背景任務進度演示</h1>
        <button onclick="startTask()">啟動任務</button>
        <button onclick="connectSSE()">連接進度</button>
        <div id="progress">進度: 0%</div>
        <div id="status"></div>
        
        <script>
        async function startTask() {
            const response = await fetch('/start-task', {method: 'POST'});
            const data = await response.json();
            document.getElementById('status').innerText = data.message;
        }
        
        function connectSSE() {
            const eventSource = new EventSource('/progress');
            eventSource.onmessage = function(event) {
                const data = JSON.parse(event.data);
                document.getElementById('progress').innerText = `進度: ${data.progress}%`;
                if (data.completed) {
                    document.getElementById('status').innerText = '任務完成！';
                    eventSource.close();
                }
            };
        }
        </script>
    </body>
    </html>
    """)
