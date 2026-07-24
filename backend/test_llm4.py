import asyncio
import traceback
from agents.qwen_client import call_llm
from agents.order_agent import SYSTEM_PROMPT

async def main():
    messages = [{"role": "user", "content": "Create a purchase order from VEND-001 with 200 units of Lavender Soap Bars, deliver by 2026-07-15"}]
    try:
        res = await call_llm(SYSTEM_PROMPT, messages)
        print("Result:", res)
    except Exception as e:
        traceback.print_exc()

asyncio.run(main())
