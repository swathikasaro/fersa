import asyncio
import traceback
from agents.qwen_client import call_llm
from agents.order_agent import SYSTEM_PROMPT

async def main():
    messages = [{"role": "user", "content": "Create a Purchase Order for Pure Care Wholesale for 10 units of Aloe Vera Gel to be delivered on 2026-06-01."}]
    res = await call_llm(SYSTEM_PROMPT, messages)
    print("Result:", res)

asyncio.run(main())
