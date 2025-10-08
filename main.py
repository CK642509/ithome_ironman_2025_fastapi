import cv2
import threading
from fastapi import FastAPI, HTTPException

app = FastAPI()

# --- 狀態管理 ---
# 使用一個字典來存放共享狀態，未來更容易擴充
recording_status = {
    "is_recording": False,
    "thread": None
}

# --- 長時間執行的任務 ---
def record_webcam():
    """
    執行 webcam 錄影的函式，這是一個長時間的阻塞任務。
    """
    global recording_status
    
    # 嘗試打開預設的 webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Cannot open camera")
        # 在實際應用中，應有更完善的錯誤通知機制
        recording_status["is_recording"] = False
        return

    # 取得影像的寬高
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    
    # 定義影片編碼器與建立 VideoWriter 物件
    fourcc = cv2.VideoWriter_fourcc(*'mp4v') # 使用 MP4 編碼
    out = cv2.VideoWriter('output.mp4', fourcc, 20.0, (width, height))

    print("Recording started...")
    # 只要 is_recording 為 True，就持續錄影
    while recording_status["is_recording"]:
        ret, frame = cap.read()
        if not ret:
            print("Can't receive frame (stream end?). Exiting ...")
            break
        out.write(frame)

    # 釋放資源
    cap.release()
    out.release()
    cv2.destroyAllWindows()
    print("Recording stopped and resources released.")


# --- API Endpoints ---
@app.get("/")
async def root():
    """ 用於測試服務是否仍在回應 """
    return {"message": "Hello World"}

@app.post("/start")
async def start_recording():
    """ 開始錄影 """
    global recording_status
    if recording_status["is_recording"]:
        raise HTTPException(status_code=400, detail="Already recording.")

    recording_status["is_recording"] = True
    # 建立一個新的執行緒來執行 record_webcam 函式
    recording_status["thread"] = threading.Thread(target=record_webcam)
    recording_status["thread"].start()
    
    return {"message": "Started recording."}

@app.post("/stop")
async def stop_recording():
    """ 停止錄影 """
    global recording_status
    if not recording_status["is_recording"]:
        raise HTTPException(status_code=400, detail="Not currently recording.")

    # 設定旗標為 False，通知執行緒停止
    recording_status["is_recording"] = False
    # 等待執行緒完全結束
    if recording_status["thread"]:
        recording_status["thread"].join()
        recording_status["thread"] = None
        
    return {"message": "Stopped recording."}