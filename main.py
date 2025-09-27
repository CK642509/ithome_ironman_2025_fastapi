import os

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse

app = FastAPI()


@app.get("/")
async def read_root():
    return {"message": "Hello World"}


@app.get("/demo")
async def get_demo():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Video Demo</title>
    </head>
    <body>
        <div>
            <h1>Video Streaming Demo</h1>
            <video width="800" height="600" controls>
                <source src="/video" type="video/mp4">
                Your browser does not support the video tag.
            </video>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content, status_code=200)


@app.get("/video")
async def get_video():
    def iterfile(file_path: str):
        with open(file_path, mode="rb") as file_like:
            while True:
                chunk = file_like.read(1024 * 1024)  # 1MB chunks
                if not chunk:
                    break
                yield chunk
    
    video_path = "assets/record.mp4"
    
    # 檢查檔案是否存在
    if not os.path.exists(video_path):
        return {"error": "Video file not found"}
    
    return StreamingResponse(
        iterfile(video_path),
        media_type="video/mp4",
        headers={"Content-Disposition": "inline; filename=record.mp4"}
    )

