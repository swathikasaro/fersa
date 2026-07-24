import httpx
import json
import os
from typing import Dict, Any, List, Optional
from config import get_settings

settings = get_settings()

async def call_llm(system_prompt: str, messages: List[Dict[str, str]], format: str = "json") -> Any:
    """Call the configured LLM (e.g. llama3.2:3b) via Ollama."""
    url = f"{settings.ollama_host}/api/chat"
    
    full_messages = [{"role": "system", "content": system_prompt}] + messages
    
    payload = {
        "model": settings.llm_model,
        "messages": full_messages,
        "stream": False,
        "options": {
            "num_predict": 1024,
            "temperature": 0,
        }
    }
    
    if format == "json":
        payload["format"] = "json"
        
    async with httpx.AsyncClient(timeout=90.0) as client:
        try:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            content = response.json()["message"]["content"]
            
            if format == "json":
                return json.loads(content)
            return content
        except Exception as e:
            model = settings.llm_model
            print(f"Error calling LLM ({model}): {e}")
            return None
