import threading
import time

def never_ending_task():
    """
    這個任務會永遠在背景執行，它永遠不會結束。
    """
    thread_id = threading.get_ident()
    print(f"--- [Thread ID: {thread_id}] 背景任務已啟動，並將永久運行... ---")
    
    count = 0
    while True:
        # 模擬背景持續工作
        print(f"--- [Thread ID: {thread_id}] ...背景工作中 ({count})... ---")
        time.sleep(2)
        count += 1
        raise Exception("模擬背景任務中的未處理例外")

# --- 主程式開始 ---

print(">>> 主程式已啟動。")

# 建立一個執行無限迴圈任務的「非守護執行緒」
# non-daemon thread (預設就是 non-daemon)
thread = threading.Thread(target=never_ending_task)

# 啟動執行緒
thread.start()

# 主執行緒的工作非常簡單，就是印出這句話然後就結束了
print(">>> 主程式的任務已完成，即將退出...")
print(">>> 理論上，程式應該在這裡結束。但它會因為背景執行緒而卡住。")

# (主執行緒的程式碼到此結束)