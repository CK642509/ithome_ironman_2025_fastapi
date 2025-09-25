import io
import time

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
import pyautogui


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


@app.get("/desktop-stream")
async def desktop_stream():
    return StreamingResponse(
        generate_desktop_stream(),
        media_type="multipart/x-mixed-replace; boundary=frame",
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
