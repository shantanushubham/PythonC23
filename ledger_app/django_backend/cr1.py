import asyncio


async def greet(name: str, delay: float):  # Coroutine
    print(f"-> {name}: starting")
    # Wait sometime
    await asyncio.sleep(delay)
    print(f"<- {name}: finished after {delay}s")
    # raise Exception("Test exception")
    return f"Hello, {name}!"


async def main():
    greet_coroutine = greet("Shantanu", 0.5)
    print("Type of greet_coroutine:", type(greet_coroutine))
    print("Nothing inside greet() is printed yet!")

    result = None
    try:
        result = await greet_coroutine
        # result = asyncio.run(greet_coroutine)
    except Exception as e:
        print("Exception:", e)
    print("Result:  ", result)


main_courtine = main()

# await main_courtine

asyncio.run(main_courtine)
