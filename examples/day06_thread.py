import threading
import time
import os

def worker(worker_id):
    # os.getpid() 取得行程ID，threading.get_ident() 取得執行緒ID
    print(f"Worker {worker_id} - Process ID: {os.getpid()}, Thread ID: {threading.get_ident()} - 開始工作")
    time.sleep(2)
    print(f"Worker {worker_id} - Process ID: {os.getpid()}, Thread ID: {threading.get_ident()} - 完成工作")

if __name__ == "__main__":
    print("主執行緒開始")
    
    # 建立兩個執行緒
    t1 = threading.Thread(target=worker, args=(1,))
    t2 = threading.Thread(target=worker, args=(2,))
    
    # 啟動執行緒
    t1.start()
    t2.start()
    
    print("主執行緒繼續執行...")
    
    # 等待所有子執行緒結束
    t1.join()
    t2.join()
    
    print("主執行緒結束")