import asyncio
import contextvars
import threading
import time


def threading_context():
    print("=== threading.local: данные, привязанные к потоку ===")
    local = threading.local()

    def worker(name):
        local.name = name
        time.sleep(0.1)
        print(f"поток {threading.current_thread().name}: local.name = {local.name}")

    t1 = threading.Thread(target=worker, args=("A",), name="T1")
    t2 = threading.Thread(target=worker, args=("B",), name="T2")
    t1.start()
    t2.start()
    t1.join()
    t2.join()


def contextvars_context():
    print("\n=== contextvars.ContextVar: request-scoped данные ===")
    user_id = contextvars.ContextVar("user_id", default=None)

    def handle_request(uid):
        token = user_id.set(uid)
        try:
            print(f"обработка запроса user_id = {user_id.get()}")
        finally:
            user_id.reset(token)

    handle_request("u-123")
    handle_request("u-456")
    print(f"после сброса user_id = {user_id.get()}")


async def _timeout_demo():
    def long_operation():
        time.sleep(0.5)
        return "готово"

    try:
        result = await asyncio.wait_for(asyncio.to_thread(long_operation), timeout=0.1)
        print(f"результат: {result}")
    except asyncio.TimeoutError:
        print("TimeoutError: операция превысила таймаут")


def timeout_context():
    print("\n=== Таймаут операции ===")
    asyncio.run(_timeout_demo())


async def _cancellation_demo():
    async def worker():
        try:
            await asyncio.sleep(10)
        except asyncio.CancelledError:
            print("worker: отменён")
            raise

    task = asyncio.create_task(worker())
    await asyncio.sleep(0.1)
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        print("main: задача отменена")


def cancellation_context():
    print("\n=== Отмена asyncio.Task ===")
    asyncio.run(_cancellation_demo())


def deadline_context():
    print("\n=== Deadline: дедлайн в конкретное время ===")
    deadline = time.monotonic() + 0.1

    def operation():
        while time.monotonic() < deadline:
            time.sleep(0.01)
        return "успели"

    try:
        result = operation()
        print(f"результат: {result}")
    except TimeoutError:
        print("TimeoutError: дедлайн истёк")


if __name__ == "__main__":
    threading_context()
    contextvars_context()
    timeout_context()
    cancellation_context()
    deadline_context()