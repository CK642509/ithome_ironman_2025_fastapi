import asyncio
import queue
import time
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager

import cv2
from fastapi import FastAPI
from fastapi.responses import StreamingResponse

# --- 共享資源 ---
# 使用字典來管理共享資源，方便在 lifespan 中初始化
shared_state = {
    "executor": None,
    "sequential_worker_thread": None,
    "task_queue": queue.Queue(),
    "result_queue": queue.Queue(),
    "sse_queue": None,  # 將在 lifespan 中初始化
    "latest_frame": None,
    "sse_task": None,  # 追蹤 SSE 背景任務
    "shutdown_event": threading.Event()  # 用於優雅關閉
}

# --- 模擬 AI 處理 ---
def fast_object_detection(frame):
    time.sleep(0.02)
    return "Fast Detection Result"

def slow_pose_tracking(frame, previous_state):
    time.sleep(0.1)
    new_state = {"timestamp": time.time(), "last_frame_shape": frame.shape}
    return "Slow Tracking Result", new_state

def very_slow_scene_analysis(frame):
    time.sleep(1.0)
    h, w, _ = frame.shape
    return f"Scene Analysis: {w}x{h} @ {int(time.time())}"

# --- 循序任務的 Worker ---
def sequential_worker():
    """
    這是一個獨立線程執行的函數，它是一個消費者。
    它確保了 slow_pose_tracking 任務是按順序執行的。
    """
    while not shared_state["shutdown_event"].is_set():
        try:
            frame, prev_state = shared_state["task_queue"].get(timeout=1.0)
            if frame is None: # 收到結束信號
                break
            result, new_state = slow_pose_tracking(frame, prev_state)
            shared_state["result_queue"].put((result, new_state))
            shared_state["task_queue"].task_done()
        except queue.Empty:
            continue  # 超時後繼續檢查 shutdown_event

# --- SSE 背景任務 ---
async def sse_background_task():
    """
    獨立的背景協程，每秒讀取一次最新 frame 進行分析
    """
    try:
        while not shared_state["shutdown_event"].is_set():
            await asyncio.sleep(1)
            if shared_state["latest_frame"] is not None:
                # 使用 run_in_executor 執行 blocking 函數 (相容 Python 3.7+)
                loop = asyncio.get_running_loop()
                analysis_result = await loop.run_in_executor(
                    None, very_slow_scene_analysis, shared_state["latest_frame"]
                )
                await shared_state["sse_queue"].put(analysis_result)
    except asyncio.CancelledError:
        print("SSE background task cancelled")
        raise

# --- Lifespan 管理資源 ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- 應用啟動時 ---
    print("Application starting up...")
    # 1. 初始化 asyncio.Queue (必須在事件迴圈中初始化)
    shared_state["sse_queue"] = asyncio.Queue()
    
    # 2. 初始化線程池
    shared_state["executor"] = ThreadPoolExecutor(max_workers=4)
    
    # 3. 啟動循序任務的 Worker Thread
    shared_state["sequential_worker_thread"] = threading.Thread(target=sequential_worker, daemon=True)
    shared_state["sequential_worker_thread"].start()

    # 4. 啟動 SSE 背景協程
    shared_state["sse_task"] = asyncio.create_task(sse_background_task())

    yield # 應用程式運行

    # --- 應用關閉時 ---
    print("Application shutting down...")
    # 1. 設置關閉事件
    shared_state["shutdown_event"].set()
    
    # 2. 取消 SSE 背景任務
    if shared_state["sse_task"]:
        shared_state["sse_task"].cancel()
        try:
            await shared_state["sse_task"]
        except asyncio.CancelledError:
            pass
    
    # 3. 關閉線程池
    shared_state["executor"].shutdown(wait=True)
    
    # 4. 發送信號讓循序 Worker 結束
    shared_state["task_queue"].put((None, None))
    if shared_state["sequential_worker_thread"].is_alive():
        shared_state["sequential_worker_thread"].join(timeout=5.0)

app = FastAPI(lifespan=lifespan)

# --- 主影像串流生成器 ---
async def video_generator():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Cannot open camera")
        return
        
    try:
        loop = asyncio.get_running_loop()
        previous_tracking_state = None

        while True:
            success, frame = cap.read()
            if not success:
                break
            
            # 將最新 frame (的複本) 存起來供 SSE 任務使用
            shared_state["latest_frame"] = frame.copy()

            # 提交並行任務到線程池
            future1 = loop.run_in_executor(shared_state["executor"], fast_object_detection, frame)
            
            # 提交循序任務到佇列
            shared_state["task_queue"].put((frame, previous_tracking_state))
            
            # 等待結果
            # 從佇列中 get 是 blocking 操作，也需要放入 executor
            future2 = loop.run_in_executor(None, shared_state["result_queue"].get)

            detect_result = await future1
            track_result, new_state = await future2
            
            previous_tracking_state = new_state # 更新狀態

            # 將結果繪製到畫面上
            cv2.putText(frame, detect_result, (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(frame, track_result, (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            
            ret, buffer = cv2.imencode('.jpg', frame)
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
    
    finally:
        # 確保攝影機資源被釋放
        cap.release()

# --- SSE 串流生成器 ---
async def sse_generator():
    try:
        while True:
            message = await shared_state["sse_queue"].get()
            yield f"data: {message}\n\n"
    except asyncio.CancelledError:
        print("SSE client disconnected.")

# --- API Endpoints ---
@app.get("/video_feed")
async def video_feed():
    return StreamingResponse(video_generator(), media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/sse_feed")
async def sse_feed():
    return StreamingResponse(sse_generator(), media_type="text/event-stream")

@app.get("/")
async def index():
    return {"message": "Welcome to the FastAPI Video and SSE Service"}
