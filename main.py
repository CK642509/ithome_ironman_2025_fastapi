import os

from fastapi import FastAPI, HTTPException, Request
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
async def get_video(request: Request):
    range_header = request.headers.get("range")
    if not range_header:
        raise HTTPException(status_code=416, detail="Range header missing")
    
    VIDEO_PATH = "assets/record.mp4"

    # 解析 Range 標頭 (e.g. bytes=1000-)
    start, end = range_header.replace("bytes=", "").split("-")
    start = int(start)
    file_size = os.path.getsize(VIDEO_PATH)
    end = int(end) if end else file_size - 1
    chunk_size = end - start + 1

    def iterfile(start_pos, end_pos):
        with open(VIDEO_PATH, "rb") as f:
            f.seek(start_pos)
            yield f.read(chunk_size)

    headers = {
        "Content-Range": f"bytes {start}-{end}/{file_size}",
        "Accept-Ranges": "bytes",
        "Content-Length": str(chunk_size),
    }
    return StreamingResponse(iterfile(start, end), media_type="video/mp4", headers=headers, status_code=206)

