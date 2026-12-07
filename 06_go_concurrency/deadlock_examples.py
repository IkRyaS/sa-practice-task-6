import asyncio
import queue
import threading
import time


def deadlock_lock_order():
    print("=== 1. Deadlock из-за разного порядка захвата блокировок ===")
    lock_a = threading.Lock()
    lock_b = threading.Lock()

    def t1():
        with lock_a:
            time.sleep(0.1)
            with lock_b:
                print("t1: захватил обе")

    def t2():
        with lock_b:
            time.sleep(0.1)
            with lock_a:
                print("t2: захватил обе")

    th1 = threading.Thread(target=t1, name="T1", daemon=True)
    th2 = threading.Thread(target=t2, name="T2", daemon=True)
    th1.start()
    th2.start()
    th1.join(timeout=1)
    th2.join(timeout=1)
    if th1.is_alive() or th2.is_alive():
        print("deadlock: обе горутины ждут друг друга")


def deadlock_queue_full():
    print("\n=== 2. Deadlock: очередь заполнена, никто не читает ===")
    q = queue.Queue(maxsize=1)

    def producer():
        for i in range(3):
            print(f"producer: попытка положить {i}")
            try:
                q.put(i, timeout=0.5)
                print(f"producer: положил {i}")
            except queue.Full:
                print(f"producer: queue.Full на {i} — потребителя нет, deadlock")
                return

    t = threading.Thread(target=producer, daemon=True)
    t.start()
    t.join(timeout=2)
    if t.is_alive():
        print("deadlock: producer заблокирован на q.put, потребителя нет")


def deadlock_join_self():
    print("\n=== 3. Deadlock: поток ждёт сам себя через join ===")
    main = threading.current_thread()
    try:
        main.join(timeout=0.5)
        print("join вернулся")
    except RuntimeError as e:
        print(f"RuntimeError: {e}")


async def _asyncio_deadlock_main():
    async def never_done():
        await asyncio.Event().wait()

    task = asyncio.create_task(never_done())
    try:
        await asyncio.wait_for(task, timeout=0.5)
    except asyncio.TimeoutError:
        print("asyncio: wait_for прервал ожидание")
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass


def deadlock_asyncio():
    print("\n=== 4. Deadlock в asyncio: await без завершения ===")
    asyncio.run(_asyncio_deadlock_main())


if __name__ == "__main__":
    deadlock_lock_order()
    deadlock_queue_full()
    deadlock_join_self()
    deadlock_asyncio()