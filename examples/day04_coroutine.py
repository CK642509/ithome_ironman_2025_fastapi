import asyncio

async def my_coroutine():
    print("協程開始執行")
    await asyncio.sleep(1) # 在這裡暫停，交出控制權
    print("協程恢復執行")

# 注意！直接呼叫協程函式並不會執行它
# 它只會回傳一個協程物件
coro_obj = my_coroutine()
print(coro_obj)