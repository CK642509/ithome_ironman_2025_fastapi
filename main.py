import logging
from datetime import datetime

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


# 設定 logger
logger = logging.getLogger("uvicorn")

app = FastAPI()


@app.get("/")
def read_root():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 讀取根目錄")
    return {"message": "Hello World"}

@app.middleware("http")
async def log_errors_middleware(request: Request, call_next):
    try:
        # 嘗試處理請求
        response = await call_next(request)
        return response
    except Exception as e:
        # 捕捉到任何繼承自 Exception 的錯誤
        logger.error(f"Unhandled error: {e}")
        # 你可以在這裡回傳一個通用的錯誤訊息
        return JSONResponse(
            status_code=500,
            content={"message": "Internal Server Error"},
        )

@app.get("/divide/{a}/{b}")
async def divide(a: int, b: int):
    # 這個路由可能會觸發 ZeroDivisionError
    return {"result": a / b}
