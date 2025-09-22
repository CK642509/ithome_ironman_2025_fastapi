from contextlib import asynccontextmanager
from fastapi import FastAPI
import time

# 模擬一個大型資源，例如 AI 模型
ml_models = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 在應用程式啟動時執行
    print("應用程式啟動中...")
    print("正在載入 AI 模型...")
    # 模擬耗時的載入過程
    time.sleep(3) 
    ml_models["my_model"] = "這是一個很棒的 AI 模型"
    print("模型載入完成！")
    
    yield
    
    # 在應用程式關閉時執行
    print("應用程式關閉中...")
    ml_models.clear()
    print("模型已卸載，資源已清理。")

app = FastAPI(lifespan=lifespan)

@app.get("/")
async def read_root():
    return {"message": "Hello World"}

@app.get("/predict")
async def predict():
    # 在 API 中直接使用已經載入好的模型
    model = ml_models.get("my_model")
    if model:
        return {"prediction": f"使用 '{model}' 進行預測"}
    return {"error": "模型尚未載入"}