import asyncio
import time

async def process_image_async(image_id):
    print(f"開始處理圖像 {image_id}")
    await asyncio.sleep(2)  # 模擬非同步 AI 模型推理
    print(f"圖像 {image_id} 處理完成")
    return f"result_{image_id}"

async def main_async():
    start_time = time.time()
    
    # 並行處理三張圖像
    tasks = [
        process_image_async(1),
        process_image_async(2),
        process_image_async(3)
    ]
    
    results = await asyncio.gather(*tasks)
    
    end_time = time.time()
    print(f"總處理時間：{end_time - start_time:.2f} 秒")
    print(f"處理結果：{results}")

# 執行結果：總共只需要 2 秒
asyncio.run(main_async())