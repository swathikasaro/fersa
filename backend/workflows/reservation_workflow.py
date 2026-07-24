"""
Reservation Workflow — implemented as a CheiAI Pipeline.

Stages:
  1. parse_and_resolve  → LLM extraction + entity resolution
  2. build_preview      → validate products, build confirmation payload
  3. [HITL GATE]        → user Confirms on the frontend
  4. execute_saga       → release + reassign + compensation
"""
from cheiai_adapter import Pipeline, StateFile
from agents.reservation_agent import ReservationAgent
from tools.erp_reservation_tools import execute_release_and_reassign, execute_release_only
from typing import Dict, Any, List

_agent = ReservationAgent()


class ReservationWorkflow:

    def __init__(self):
        self._pipeline = (
            Pipeline("reservation_workflow")
            .step(self._parse_and_resolve)
        )

    # ── STEP 1: Parse + resolve entities → build preview ──────────
    async def _parse_and_resolve(self, state: StateFile) -> Dict[str, Any]:
        message = state.get("user_message")
        session_id = state.get("session_id")
        user_id = state.get("user_id")
        history = state.get("history")

        result = await _agent.handle_message(message, session_id, user_id, history)
        return {"agent_result": result, "workflow_step": "preview_ready"}

    # ── ENTRY POINT: New user message ──────────────────────────────
    async def process_user_input(
        self, message: str, session_id: str, user_id: str, history: List[Dict[str, str]] = None
    ) -> Dict[str, Any]:
        session_state = StateFile(session_id)
        last_status = session_state.get("status")
        
        # Handle natural language confirmation/rejection
        if last_status == "pending_confirmation":
            msg_lower = message.lower().strip()
            if msg_lower in ["yes", "proceed", "confirm", "ok"]:
                preview = session_state.get("preview")
                return await self.confirm_and_execute(session_state.state_id, preview, session_id, user_id)
            elif msg_lower in ["no", "cancel", "reject", "stop"]:
                session_state.update({"status": "cancelled"}, message="User rejected reallocation via chat")
                return {
                    "reply": "Understood. The reallocation was NOT performed. The products remain with the original customer.",
                    "state": "cancelled"
                }

        state = await self._pipeline.run({
            "user_message": message,
            "session_id": session_id,
            "user_id": user_id,
            "history": history,
            "workflow": "reservation",
            "status": "processing"
        })

        result = state.get("agent_result", {})

        # If we have a preview, persist it under the state_id as the token
        if result.get("state") == "awaiting_confirmation" and "preview_payload" in result:
            # The state_id IS the confirmation token
            result["preview_payload"]["token"] = state.state_id
            state.update(
                {"preview": result["preview_payload"], "status": "pending_confirmation"},
                message="Preview generated — awaiting user confirmation"
            )

        return result

    # ── CONFIRMATION: User clicked Confirm on frontend ─────────────
    async def confirm_and_execute(
        self, token: str, payload: Dict[str, Any], session_id: str, user_id: str
    ) -> Dict[str, Any]:
        """
        Confirms the reservation operation. 
        TRUSTS the payload from the frontend for 'moving_lines' (quantities and selection),
        but validates against the source/target customers in the state file for security.
        """
        # Load the persisted state (token = state_id)
        state = StateFile.load(token)

        if not state:
            return {"status": "error", "message": "Invalid or expired confirmation token."}

        if state.get("status") == "completed":
            return {"status": "error", "message": "This operation has already been completed."}

        # 1. Authoritative Data from State
        preview_ref = state.get("preview", {})
        source_id = preview_ref.get("from_customer", {}).get("id")
        action = preview_ref.get("action")
        target_id = None
        if action == "reassign":
            to_customer = preview_ref.get("to_customer")
            if to_customer:
                target_id = to_customer.get("id")

        # 2. User-edited Data from Payload (quantities and selection)
        # Frontend sends 'moving_lines' which may be a subset of the original
        lines_to_process = payload.get("moving_lines", [])
        
        if not lines_to_process:
            return {"status": "error", "message": "No reservation lines selected for processing."}

        # Prepare tool-compatible list: [{'line_id': 'RES-1', 'quantity': 10}, ...]
        operation_lines = [
            {"line_id": l["line_id"], "quantity": int(l["quantity"])} 
            for l in lines_to_process
        ]

        state.update({"status": "executing", "executed_lines": operation_lines}, message="Execution started with manual overrides")

        if action == "reassign":
            execution_result = await execute_release_and_reassign(
                session_id=session_id,
                user_id=user_id,
                source_customer_id=source_id,
                target_customer_id=target_id,
                lines=operation_lines
            )
            state.update(
                {"status": "completed", "result": execution_result},
                message="Saga completed"
            )
            return execution_result
        
        if action == "release":
            execution_result = await execute_release_only(
                session_id=session_id,
                user_id=user_id,
                source_customer_id=source_id,
                lines=operation_lines
            )
            state.update(
                {"status": "completed", "result": execution_result},
                message="Release operation completed"
            )
            return execution_result

        return {"status": "error", "message": f"Action '{action}' not yet implemented."}
