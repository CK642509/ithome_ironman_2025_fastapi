import cv2
import time
import asyncio
import threading
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse

# --- 共享資源 ---
camera = None
latest_frame = None
frame_lock = threading.Lock()
stop_event = threading.Event()
previous_frame_data = {"last_object_count": 0}
# FPS 計算變數
fps_start_time = 0
fps_frame_count = 0
fps = 0
# -----------------

def capture_thread_func():
    """在背景執行緒中不斷擷取攝影機畫面的函數"""
    global latest_frame, camera
    while not stop_event.is_set():
        if camera and camera.isOpened():
            success, frame = camera.read()
            if success:
                with frame_lock:
                    latest_frame = frame.copy()
        # 稍微等待，避免 CPU 空轉
        time.sleep(1/60) # 嘗試以 60fps 擷取

@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- 應用程式啟動 ---
    global camera
    print("應用程式啟動，正在開啟攝影機...")
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        raise RuntimeError("無法開啟攝影機")
    
    # 啟動背景擷取執行緒
    capture_thread = threading.Thread(target=capture_thread_func)
    capture_thread.start()
    print("背景攝影機擷取執行緒已啟動")
    
    yield # 等待應用程式運行
    
    # --- 應用程式關閉 ---
    print("應用程式關閉，正在停止執行緒並釋放攝影機...")
    stop_event.set()
    capture_thread.join() # 等待執行緒完全停止
    if camera:
        camera.release()
    print("資源已釋放")

app = FastAPI(lifespan=lifespan)

async def generate_ai_stream():
    """影像生成器，負責從共享變數讀取畫面、模擬 AI 處理並串流"""
    global previous_frame_data, fps_start_time, fps_frame_count, fps
    
    while True:
        frame_to_process = None
        with frame_lock:
            if latest_frame is not None:
                frame_to_process = latest_frame.copy()

        if frame_to_process is None:
            await asyncio.sleep(0.1) # 如果還沒有畫面，稍等一下
            continue
        
        # FPS 計算
        if fps_frame_count == 0:
            fps_start_time = time.time()
        
        fps_frame_count += 1
        # 每 10 幀計算一次 FPS
        if fps_frame_count >= 10:
            elapsed_time = time.time() - fps_start_time
            if elapsed_time > 0:
                fps = fps_frame_count / elapsed_time
                fps_frame_count = 0
        
        # --- 模擬 AI 處理 ---
        current_object_count = previous_frame_data["last_object_count"]
        if int(time.time()) % 2 == 0:
            current_object_count += 1
        
        processing_time_ms = 100
        cv2.putText(frame_to_process, f"Processing Time: {processing_time_ms}ms", (10, 30), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame_to_process, f"Object Count: {current_object_count}", (10, 70), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        # 顯示 FPS
        cv2.putText(frame_to_process, f"FPS: {fps:.2f}", (10, 110), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 0), 2)

        await asyncio.sleep(processing_time_ms / 1000.0)

        previous_frame_data["last_object_count"] = current_object_count
        # --- AI 處理結束 ---

        ret, buffer = cv2.imencode('.jpg', frame_to_process)
        if not ret:
            continue
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.get("/ai-video-stream")
async def video_feed():
    """提供 AI 處理後的影像串流"""
    return StreamingResponse(generate_ai_stream(), 
                             media_type='multipart/x-mixed-replace; boundary=frame')

@app.get("/demo", response_class=HTMLResponse)
async def hello_world():
    return """
    <body style="background: white;">
        <div style="margin: 0px auto;">
            <img src="/ai-video-stream" />
        </div>
    </body>
    """
