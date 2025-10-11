import time
import os
from celery import Celery
from celery.exceptions import Ignore
from celery.result import AsyncResult

app = Celery(
    "tasks",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0"
)


@app.task(bind=True)
def process_video_task(self, temp_file_path: str):
    """Celery Worker 執行的影片處理任務"""
    try:
        total_frames = 100
        for i in range(total_frames):
            # 檢查是否接收到撤銷指令

            result = AsyncResult(self.request.id, app=app)
            if result.state == 'REVOKED':
                # 清理資源後，拋出 Ignore 使任務狀態變為 REVOKED
                if os.path.exists(temp_file_path):
                    os.remove(temp_file_path)
                raise Ignore()

            # ... 模擬影片處理 ...
            time.sleep(0.5)

            # 使用 update_state 更新自定義的進度元數據
            self.update_state(state="PROGRESS", meta={"progress": (i + 1)})

        # 處理完成
        return {"status": "Completed", "result_path": "..."}
    finally:
        # 確保無論如何暫存檔都會被刪除
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
