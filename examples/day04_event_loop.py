import asyncio

async def main():
    print("主程式開始")
    # await 會告訴事件迴圈：執行 my_coroutine，並在這裡等待它完成
    await my_coroutine() 
    print("主程式結束")

async def my_coroutine():
    print("協程開始執行")
    await asyncio.sleep(1) 
    print("協程恢復執行")

# asyncio.run(main()) 就是啟動事件迴圈，並將 main 協程作為第一個任務執行的指令
asyncio.run(main())