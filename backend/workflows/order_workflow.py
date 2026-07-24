from cheiai_adapter import Pipeline, StateFile
from agents.order_agent import OrderAgent
from tools.erp_order_tools import execute_order_creation
from typing import Dict, Any

_agent = OrderAgent()

class OrderWorkflow:
    def __init__(self):
        self._pipeline = (
            Pipeline("order_workflow")
            .step(self._parse_and_resolve)
        )

    async def _parse_and_resolve(self, state: StateFile) -> Dict[str, Any]:
        message = state.get("user_message")
        session_id = state.get("session_id")
        user_id = state.get("user_id")
        history = state.get("history")

        result = await _agent.handle_message(message, session_id, user_id, history)
        return {"agent_result": result}

    async def process_user_input(self, message: str, session_id: str, user_id: str, history: list = None) -> Dict[str, Any]:
        state = await self._pipeline.run({
            "user_message": message,
            "session_id": session_id,
            "user_id": user_id,
            "workflow": "order_creation",
            "status": "processing",
            "history": history
        })

        result = state.get("agent_result", {})

        if result.get("state") == "awaiting_confirmation" and "preview_payload" in result:
            result["preview_payload"]["token"] = state.state_id
            state.update({"preview": result["preview_payload"], "status": "pending_confirmation"})

        return result

    async def confirm_and_execute(self, token: str, payload: Dict[str, Any], session_id: str, user_id: str) -> Dict[str, Any]:
        state = StateFile.load(token)
        if not state:
            return {"status": "error", "message": "Invalid token."}
        
        preview = state.get("preview")
        order_type = preview.get("order_type")
        entity_id = preview.get("entity", {}).get("id")
        items = preview.get("items", [])

        execution_result = await execute_order_creation(
            session_id=session_id,
            user_id=user_id,
            order_type=order_type,
            entity_id=entity_id,
            items=items
        )
        
        state.update({"status": "completed", "result": execution_result})
        return execution_result
