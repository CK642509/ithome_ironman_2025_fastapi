import time

def process_image_sync(image_id):
    print(f"開始處理圖像 {image_id}")
    time.sleep(2)  # 模擬 AI 模型推理需要 2 秒
    print(f"圖像 {image_id} 處理完成")
    return f"result_{image_id}"

def main_sync():
    start_time = time.time()
    
    # 依序處理三張圖像
    result1 = process_image_sync(1)
    result2 = process_image_sync(2)
    result3 = process_image_sync(3)
    
    end_time = time.time()
    print(f"總處理時間：{end_time - start_time:.2f} 秒")
    print(f"處理結果：{[result1, result2, result3]}")

# 執行結果：總共需要 6 秒
main_sync()