import logging
from datetime import datetime

from fastapi import FastAPI, HTTPException


# 設定 logger
logger = logging.getLogger("uvicorn")

app = FastAPI()


@app.get("/")
def read_root():
    current_time = datetime.now().strftime("%H:%M:%S")
    logger.info(f"[{current_time}] 讀取根目錄")
    return {"message": "Hello World"}


items_db = {"item1": "Apple", "item2": "Banana"}


@app.get("/items/{item_id}")
async def read_item(item_id: str):
    if item_id not in items_db:
        # 當 item_id 不存在時，拋出 HTTPException
        # FastAPI 會自動將其轉換為標準的 HTTP 錯誤回應
        raise HTTPException(status_code=404, detail="Item not found")
    return {"item": items_db[item_id]}
