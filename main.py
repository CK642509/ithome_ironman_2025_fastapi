import io
import time

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
import pyautogui
from google import genai
from google.genai import types

# Gemini API 設定
API_KEY = "your_api_key_here"

app = FastAPI()


@app.get("/")
async def read_root():
    return {"message": "Hello World"}


def generate_desktop_stream():
    while True:
        # 擷取桌面截圖
        screenshot = pyautogui.screenshot()

        # 將圖片轉換為 bytes
        img_buffer = io.BytesIO()
        screenshot.save(img_buffer, format="JPEG", quality=70)
        img_buffer.seek(0)

        # 準備 multipart 格式資料
        yield (
            b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + img_buffer.read() + b"\r\n"
        )

        time.sleep(0.1)  # 控制幀率


def generate_gemini_stream():
    """生成 Gemini AI 回應的串流資料"""
    client = genai.Client(api_key=API_KEY)
    
    response = client.models.generate_content_stream(
        model="gemini-2.5-flash",
        contents=["Explain how AI works"],
        config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_budget=0)  # 關閉思考模式
        ),
    )
    
    for chunk in response:
        if chunk.text:
            # 將每個文字塊格式化為 Server-Sent Events 格式
            yield f"data: {chunk.text}\n\n"


@app.get("/desktop-stream")
async def desktop_stream():
    return StreamingResponse(
        generate_desktop_stream(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )


@app.get("/gemini-stream")
async def gemini_stream():
    """Gemini AI 串流回應端點"""
    return StreamingResponse(
        generate_gemini_stream(),
        media_type="text/plain; charset=utf-8",
        headers={"Cache-Control": "no-cache", "Connection": "keep-alive"}
    )

@app.get("/demo", response_class=HTMLResponse)
async def hello_world():
    return """
    <body style="background: white;">
        <div style="margin: 0px auto;">
            <img src="/desktop-stream" />
        </div>
    </body>
    """


@app.get("/gemini-demo", response_class=HTMLResponse)
async def gemini_demo():
    """Gemini AI 串流展示頁面"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Gemini AI Stream Demo</title>
        <meta charset="utf-8">
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 800px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
            }
            .container {
                background-color: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }
            h1 {
                color: #333;
                text-align: center;
                margin-bottom: 30px;
            }
            .question {
                background-color: #e3f2fd;
                padding: 15px;
                border-radius: 5px;
                margin-bottom: 20px;
                border-left: 4px solid #2196f3;
            }
            .response {
                background-color: #f9f9f9;
                padding: 20px;
                border-radius: 5px;
                min-height: 200px;
                white-space: pre-wrap;
                font-size: 16px;
                line-height: 1.6;
                border: 1px solid #ddd;
            }
            .loading {
                color: #666;
                font-style: italic;
            }
            button {
                background-color: #4CAF50;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 5px;
                cursor: pointer;
                font-size: 16px;
                margin-bottom: 20px;
            }
            button:hover {
                background-color: #45a049;
            }
            button:disabled {
                background-color: #cccccc;
                cursor: not-allowed;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🤖 Gemini AI Stream Demo</h1>
            
            <div class="question">
                <strong>問題：</strong> Explain how AI works
            </div>
            
            <button id="startBtn" onclick="startStream()">開始 AI 回應</button>
            <button id="stopBtn" onclick="stopStream()" disabled style="margin-left: 10px;">停止</button>
            
            <div id="response" class="response">
                點擊「開始 AI 回應」來獲取 Gemini AI 的即時回應...
            </div>
        </div>

        <script>
            let reader = null;
            let controller = null;
            
            async function startStream() {
                const startBtn = document.getElementById('startBtn');
                const stopBtn = document.getElementById('stopBtn');
                const responseDiv = document.getElementById('response');
                
                startBtn.disabled = true;
                stopBtn.disabled = false;
                responseDiv.textContent = '';
                responseDiv.className = 'response loading';
                responseDiv.textContent = '正在連接 Gemini AI...';
                
                try {
                    controller = new AbortController();
                    const response = await fetch('/gemini-stream', {
                        signal: controller.signal
                    });
                    
                    if (!response.ok) {
                        throw new Error(`HTTP error! status: ${response.status}`);
                    }
                    
                    reader = response.body.getReader();
                    const decoder = new TextDecoder();
                    responseDiv.textContent = '';
                    responseDiv.className = 'response';
                    
                    while (true) {
                        const { done, value } = await reader.read();
                        
                        if (done) break;
                        
                        const chunk = decoder.decode(value);
                        const lines = chunk.split('\\n');
                        
                        for (let line of lines) {
                            if (line.startsWith('data: ')) {
                                const content = line.substring(6);
                                if (content.trim()) {
                                    responseDiv.textContent += content;
                                }
                            }
                        }
                    }
                    
                } catch (error) {
                    if (error.name !== 'AbortError') {
                        responseDiv.textContent = '錯誤：' + error.message;
                        responseDiv.className = 'response';
                    }
                } finally {
                    startBtn.disabled = false;
                    stopBtn.disabled = true;
                    reader = null;
                    controller = null;
                }
            }
            
            function stopStream() {
                if (controller) {
                    controller.abort();
                }
                if (reader) {
                    reader.cancel();
                }
                
                document.getElementById('startBtn').disabled = false;
                document.getElementById('stopBtn').disabled = true;
                
                const responseDiv = document.getElementById('response');
                if (responseDiv.textContent === '正在連接 Gemini AI...') {
                    responseDiv.textContent = '已停止連接';
                } else {
                    responseDiv.textContent += '\\n\\n[已停止串流]';
                }
                responseDiv.className = 'response';
            }
        </script>
    </body>
    </html>
    """


