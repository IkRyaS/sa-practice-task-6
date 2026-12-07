import queue
import threading
import time


def nil_channel():
    print("=== Nil channel (None) ===")
    ch = None

    print("close(c): ", end="")
    try:
        ch.close()
    except AttributeError as e:
        print(f"AttributeError ({e})")

    print("c <- val: ", end="")
    try:
        ch.put(1)
    except AttributeError as e:
        print(f"AttributeError ({e})")

    print("val := <-c: ", end="")
    try:
        ch.get()
    except AttributeError as e:
        print(f"AttributeError ({e})")


def closed_channel():
    print("\n=== Closed channel (сентинел None) ===")
    ch = queue.Queue()
    ch.put(None)

    print("close(c): нет прямого аналога; используется сентинел None")
    print("c <- val: разрешено, но потребитель должен игнорировать после сентинела")

    print("val := <-c: ", end="")
    v = ch.get()
    print(f"не блокирует, получено {v}")


def unbuffered_channel():
    print("\n=== Not-nil not-closed channel (unbuffered, maxsize=1) ===")
    ch = queue.Queue(maxsize=1)

    print("close(c): нет прямого аналога")

    print("c <- val (без получателя, таймаут 0.1с): ", end="")
    try:
        ch.put(1, timeout=0.1)
        print("положено")
    except queue.Full:
        print("заблокировано (очередь заполнена)")

    ch2 = queue.Queue(maxsize=1)
    print("val := <-c (без отправителя, таймаут 0.1с): ", end="")
    try:
        ch2.get(timeout=0.1)
        print("получено")
    except queue.Empty:
        print("заблокировано (очередь пуста)")


def buffered_channel():
    print("\n=== Not-nil not-closed channel (buffered, maxsize=2) ===")
    ch = queue.Queue(maxsize=2)
    ch.put(1)
    ch.put(2)

    print("c <- val (буфер полон, таймаут 0.1с): ", end="")
    try:
        ch.put(3, timeout=0.1)
        print("положено")
    except queue.Full:
        print("заблокировано (буфер полон)")

    ch2 = queue.Queue(maxsize=2)
    print("val := <-c (буфер пуст, таймаут 0.1с): ", end="")
    try:
        ch2.get(timeout=0.1)
        print("получено")
    except queue.Empty:
        print("заблокировано (буфер пуст)")


def producer_consumer():
    print("\n=== Producer / consumer (корректный сценарий) ===")
    ch = queue.Queue(maxsize=2)

    def producer():
        for i in range(5):
            ch.put(i)
            print(f"producer: положил {i}")
        ch.put(None)

    def consumer():
        while True:
            v = ch.get()
            if v is None:
                break
            print(f"consumer: получил {v}")
            time.sleep(0.05)

    t1 = threading.Thread(target=producer)
    t2 = threading.Thread(target=consumer)
    t1.start()
    t2.start()
    t1.join()
    t2.join()


if __name__ == "__main__":
    nil_channel()
    closed_channel()
    unbuffered_channel()
    buffered_channel()
    producer_consumer()