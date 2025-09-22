import multiprocessing
import time
import os

def worker(worker_id):
    # os.getpid() 可以取得當前行程的 ID
    print(f"Worker {worker_id} - Process ID: {os.getpid()} - 開始工作")
    time.sleep(2)
    print(f"Worker {worker_id} - Process ID: {os.getpid()} - 完成工作")

if __name__ == "__main__":
    # 在 Windows 或 macOS 上，建議將行程啟動放在 __name__ == "__main__" 中
    print(f"主行程 - Process ID: {os.getpid()} - 開始")
    
    # 建立兩個程序
    p1 = multiprocessing.Process(target=worker, args=(1,))
    p2 = multiprocessing.Process(target=worker, args=(2,))
    
    # 啟動程序
    p1.start()
    p2.start()
    
    print("主行程繼續執行...")
    
    # 等待所有子程序結束
    p1.join()
    p2.join()
    
    print("主行程結束")