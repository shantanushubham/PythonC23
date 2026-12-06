import threading
import time

a = [0]

lock = threading.Lock()

def increase():
    # with lock:
        a[0] += 1


def main():

    stop_t1 = threading.Event()
    t2_finished = threading.Event()

    def t1_work():
        print("T1 running")
        for i in range(1, 6):
            print(f"T1 step: {i}")
            if stop_t1.wait(timeout=0.5):
                stop_t1.clear()
                print("T1 interrupted Waiting for T2...")
                t2_finished.wait()
            print("T1 resumed")

    def t2_work():
        print("T2 started")
        try:
            time.sleep(1.5)
        finally:
            print("T2 finished")
            t2_finished.set()

    def t3_work():
        for _ in range(3_00_000_000):
            increase()

    def t4_work():
        for _ in range(5_00_000_000):
            increase()

    t1 = threading.Thread(target=t1_work, name="T1")
    t2 = threading.Thread(target=t2_work, name="T2")

    t3 = threading.Thread(target=t3_work, name="T3")
    t4 = threading.Thread(target=t4_work, name="T4")

    t3.start()
    t4.start()

    t3.join()
    t4.join()
    print(f"Final value: {a[0]}")

    # t1.start()
    # time.sleep(1.1)

    # t2.start()
    # stop_t1.set()

main()
