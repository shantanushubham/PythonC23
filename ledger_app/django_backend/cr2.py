import asyncio
import time


async def worker(name: str, steps: int, pause: float) -> str:
    start = time.perf_counter()
    # perf_counter is a function that returns the current time in seconds.
    for step in range(1, steps + 1):
        print(f"[{name}] step {step} starting")
        await asyncio.sleep(pause)
        print(f"[{name}] step {step} done")

    total = time.perf_counter() - start
    return f"[{name}] total time: {total:.2f}s"


async def main():
    t0 = time.perf_counter()
    results = await asyncio.gather(
        worker("Coro-1", steps=3, pause=0.3),
        worker("Coro-2", steps=2, pause=0.5),
        worker("Coro-3", steps=4, pause=0.2),
        worker("Coro-4", steps=1, pause=0.8),
    )
    print("\n Summary:")
    for result in results:
        print(" -", result)
    t1 = time.perf_counter()
    print(f"Total time: {t1 - t0:.2f}s")


asyncio.run(main())
