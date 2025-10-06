import logging
from datetime import datetime

from fastapi import FastAPI
from fastapi.responses import StreamingResponse, HTMLResponse
import time

# 設定 logger
logger = logging.getLogger("uvicorn")

app = FastAPI()


@app.get("/")
def read_root():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 讀取根目錄")
    return {"message": "背景任務 API 服務"}

@app.get("/demo", response_class=HTMLResponse)
async def get_page():
    """回傳一個包含 SSE 客戶端的基本 HTML 頁面"""
    html_content = """
    <!DOCTYPE html>
    <html lang="zh-TW">
    <head>
        <meta charset="UTF-8">
        <title>SSE Demo - FastAPI</title>
        <style>
            body { font-family: system-ui, sans-serif; padding: 2rem; }
            button { margin-right: 1rem; }
            ul { margin-top: 1rem; }
        </style>
    </head>
    <body>
        <h1>🛰️ Server-Sent Events (SSE) Demo</h1>
        <button id="connect">連線</button>
        <button id="disconnect">斷線</button>
        <ul id="messages"></ul>

        <script>
            let eventSource = null;
            const messages = document.getElementById("messages");
            const connectBtn = document.getElementById("connect");
            const disconnectBtn = document.getElementById("disconnect");

            connectBtn.addEventListener("click", () => {
                if (eventSource) return;
                eventSource = new EventSource("/stream");

                eventSource.onmessage = (event) => {
                    const li = document.createElement("li");
                    li.textContent = event.data;
                    messages.appendChild(li);
                };

                eventSource.onerror = (event) => {
                    console.error("SSE 連線錯誤", event);
                    eventSource.close();
                    eventSource = null;
                };
            });

            disconnectBtn.addEventListener("click", () => {
                if (eventSource) {
                    eventSource.close();
                    eventSource = null;
                }
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


def event_stream():
    """SSE generator，每秒送出一條訊息"""
    counter = 0
    while True:
        counter += 1
        # SSE 格式：以 "data:" 開頭，以兩個換行結尾
        yield f"data: Message {counter} at {time.strftime('%X')}\n\n"
        time.sleep(1)


@app.get("/stream")
async def stream():
    """SSE endpoint"""
    return StreamingResponse(event_stream(), media_type="text/event-stream")
