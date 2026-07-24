"""
cheiai_adapter.py — Native CheiAI-compatible implementation.

This module implements the same interface patterns as the CheiAI framework
(State File Protocol, Pipeline, Tool registry) using native Python so the
codebase works today.

When the CheiAI library becomes available (requires GH_TOKEN):
  pip install git+https://${GH_TOKEN}@github.com/10DECODERS/CheiAI.git@dev#subdirectory=libs/cheiai

Simply replace these classes with the real CheiAI imports:
  from cheiai.pipeline import Pipeline
  from cheiai.state import StateFile
  from cheiai.tools import tool
"""

import json
import os
import asyncio
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional
from uuid import uuid4
from datetime import datetime


# ──────────────────────────────────────────────
# TOOL DECORATOR  (mirrors cheiai.tools.tool)
# ──────────────────────────────────────────────
_REGISTERED_TOOLS: Dict[str, Callable] = {}

def tool(name: Optional[str] = None, description: str = ""):
    """Decorator to register a callable as a CheiAI-compatible tool."""
    def decorator(fn: Callable):
        tool_name = name or fn.__name__
        _REGISTERED_TOOLS[tool_name] = fn
        fn._is_cheiai_tool = True
        fn._tool_name = tool_name
        fn._tool_description = description
        return fn
    return decorator

def list_tools() -> List[str]:
    return list(_REGISTERED_TOOLS.keys())

def get_tool(name: str) -> Optional[Callable]:
    return _REGISTERED_TOOLS.get(name)


# ──────────────────────────────────────────────
# STATE FILE  (mirrors cheiai.state.StateFile)
# ──────────────────────────────────────────────
class StateFile:
    """
    Persistent JSON state manager following the State File Protocol.
    Each workflow run gets a unique state_id. Supports history snapshots.
    """
    STATE_DIR = str(Path(__file__).resolve().parent.parent / "data" / "states")

    def __init__(self, state_id: Optional[str] = None):
        os.makedirs(self.STATE_DIR, exist_ok=True)
        self.state_id = state_id or str(uuid4())
        self._path = os.path.join(self.STATE_DIR, f"{self.state_id}.json")

        if not os.path.exists(self._path):
            self._write({
                "state_id": self.state_id,
                "created_at": datetime.utcnow().isoformat(),
                "last_updated": datetime.utcnow().isoformat(),
                "data": {},
                "history": []
            })

    def _read(self) -> Dict[str, Any]:
        with open(self._path, "r") as f:
            return json.load(f)

    def _write(self, state: Dict[str, Any]):
        with open(self._path, "w") as f:
            json.dump(state, f, indent=2)

    def get(self, key: str, default=None):
        return self._read()["data"].get(key, default)

    def set(self, key: str, value: Any, message: str = ""):
        state = self._read()
        state["history"].append({
            "timestamp": state["last_updated"],
            "key": key,
            "old_value": state["data"].get(key),
            "message": message
        })
        state["data"][key] = value
        state["last_updated"] = datetime.utcnow().isoformat()
        self._write(state)

    def update(self, data: Dict[str, Any], message: str = ""):
        state = self._read()
        state["history"].append({
            "timestamp": state["last_updated"],
            "snapshot": dict(state["data"]),
            "message": message
        })
        state["data"].update(data)
        state["last_updated"] = datetime.utcnow().isoformat()
        self._write(state)

    @property
    def data(self) -> Dict[str, Any]:
        return self._read()["data"]

    @classmethod
    def load(cls, state_id: str) -> Optional["StateFile"]:
        instance = cls.__new__(cls)
        instance.state_id = state_id
        instance.STATE_DIR = cls.STATE_DIR
        instance._path = os.path.join(cls.STATE_DIR, f"{state_id}.json")
        if not os.path.exists(instance._path):
            return None
        return instance


# ──────────────────────────────────────────────
# PIPELINE  (mirrors cheiai.pipeline.Pipeline)
# ──────────────────────────────────────────────
class Pipeline:
    """
    Sequential async step runner with shared StateFile context.
    Each step receives (state: StateFile) and returns updated state.
    """
    def __init__(self, name: str):
        self.name = name
        self._steps: List[Callable] = []

    def step(self, fn: Callable) -> "Pipeline":
        """Register a pipeline step (can be async)."""
        self._steps.append(fn)
        return self

    async def run(self, initial_data: Optional[Dict[str, Any]] = None) -> StateFile:
        state = StateFile()
        if initial_data:
            state.update(initial_data, message="Pipeline initialized")

        for step_fn in self._steps:
            if asyncio.iscoroutinefunction(step_fn):
                result = await step_fn(state)
            else:
                result = step_fn(state)

            if result is not None and isinstance(result, dict):
                state.update(result, message=f"Step '{step_fn.__name__}' complete")

        return state

    async def resume(self, state_id: str) -> Optional[StateFile]:
        """Resume a paused pipeline from existing state."""
        return StateFile.load(state_id)
