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
    <body style="font-family: Arial; padding: 20px;">
        <h2>🤖 Gemini AI Demo</h2>
        
        <p><strong>問題：</strong> Explain how AI works</p>
        
        <button id="startBtn" onclick="startStream()" style="padding: 10px; margin-right: 10px;">開始</button>
        <button id="stopBtn" onclick="stopStream()" disabled style="padding: 10px;">停止</button>
        
        <div id="response" style="border: 1px solid #ccc; padding: 15px; margin-top: 20px; min-height: 200px; white-space: pre-wrap;">
            點擊「開始」來獲取 AI 回應...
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
                responseDiv.textContent = '正在連接...';
                
                try {
                    controller = new AbortController();
                    const response = await fetch('/gemini-stream', { signal: controller.signal });
                    
                    if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
                    
                    reader = response.body.getReader();
                    const decoder = new TextDecoder();
                    responseDiv.textContent = '';
                    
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
                    }
                } finally {
                    startBtn.disabled = false;
                    stopBtn.disabled = true;
                    reader = null;
                    controller = null;
                }
            }
            
            function stopStream() {
                if (controller) controller.abort();
                if (reader) reader.cancel();
                
                document.getElementById('startBtn').disabled = false;
                document.getElementById('stopBtn').disabled = true;
                
                const responseDiv = document.getElementById('response');
                if (responseDiv.textContent === '正在連接...') {
                    responseDiv.textContent = '已停止';
                } else {
                    responseDiv.textContent += '\\n\\n[已停止]';
                }
            }
        </script>
    </body>
    """


