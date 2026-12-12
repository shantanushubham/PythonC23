import json
import urllib.request
import asyncio

url = "http://localhost:3000/api/test"


async def call_node_backend():
    request = urllib.request.Request(url, method="POST")
    with urllib.request.urlopen(request, timeout=0.5) as response:
        status = response.status
        body = response.read().decode()
        data = json.loads(body)
        return status, data


async def main():
    result = await call_node_backend()
    print(result)


asyncio.run(main())
