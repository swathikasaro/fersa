import asyncio
import httpx
import traceback
import json

async def main():
    url = "http://164.52.202.190:11434/api/chat"
    payload = {
        "model": "llama3.2:3b",
        "messages": [{"role": "user", "content": "hello"}],
        "stream": False
    }
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            print("Response:", response.text)
    except Exception as e:
        print("EXCEPTION:")
        traceback.print_exc()

asyncio.run(main())
