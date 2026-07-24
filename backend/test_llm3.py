import asyncio
import httpx
from agents.order_agent import SYSTEM_PROMPT

async def main():
    url = "http://164.52.202.190:11434/api/chat"
    payload = {
        "model": "llama3.2:3b",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": "Create a Purchase Order for Pure Care Wholesale for 10 units of Aloe Vera Gel to be delivered on 2026-06-01."}
        ],
        "stream": False,
        "format": "json",
        "options": {
            "num_predict": 256,
            "temperature": 0
        }
    }
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(url, json=payload)
        content = response.json()["message"]["content"]
        print("RAW CONTENT:", content)

asyncio.run(main())
