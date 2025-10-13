import torch
from fastapi import FastAPI
from pydantic import BaseModel, Field
from typing import List, Optional

# --- Pydantic Models for Response ---
class GpuDevice(BaseModel):
    index: int = Field(..., description="GPU 裝置索引")
    name: str = Field(..., description="GPU 型號名稱")

class GpuInfo(BaseModel):
    cuda_available: bool = Field(..., description="CUDA 是否可用")
    device_count: int = Field(..., description="可用的 GPU 數量")
    devices: Optional[List[GpuDevice]] = Field(None, description="GPU 裝置列表")

# --- FastAPI App ---
app = FastAPI(
    title="GPU Check API",
    description="一個用於檢查 PyTorch CUDA 可用性的簡單 API",
    version="1.0.0"
)

@app.get("/api/gpu-check", response_model=GpuInfo)
def check_gpu_status():
    """
    檢查 PyTorch 是否可以使用 CUDA GPU，並返回詳細資訊。
    """
    is_available = torch.cuda.is_available()
    device_count = torch.cuda.device_count() if is_available else 0
    devices_info = []

    if is_available:
        for i in range(device_count):
            devices_info.append(
                GpuDevice(index=i, name=torch.cuda.get_device_name(i))
            )

    return GpuInfo(
        cuda_available=is_available,
        device_count=device_count,
        devices=devices_info if devices_info else None
    )

@app.get("/")
def read_root():
    return {"message": "Welcome to the GPU Check API. Go to /api/gpu-check to see GPU status."}
