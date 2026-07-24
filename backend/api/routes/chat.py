"""
Gap 1 Fix: Apply JWT auth dependency to protected routes.
Gap 2 Fix: Return all FR-SR-08 required fields from audit query.
"""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any, Optional, List
from workflows.reservation_workflow import ReservationWorkflow
from workflows.order_workflow import OrderWorkflow
from agents.router import route_intent
from agents.query_agent import QueryAgent
from api.middleware.auth import get_current_user
from cheiai_adapter import StateFile
import uuid
import time
from datetime import datetime

router = APIRouter()
res_workflow = ReservationWorkflow()
order_workflow = OrderWorkflow()
query_agent = QueryAgent()


class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None
    user_id: str = "default_user"


class ConfirmRequest(BaseModel):
    token: str
    payload: Dict[str, Any]
    session_id: str
    user_id: str


@router.post("")
async def chat_endpoint(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user)   # ← FR-SR-10 enforced
):
    start = time.time()
    start_ts = datetime.now().strftime("%H:%M:%S")
    session_id = request.session_id or str(uuid.uuid4())
    user_id = current_user["username"]

    session_state = StateFile(session_id)
    history = session_state.get("history", [])
    history = history[-10:]
    history.append({"role": "user", "content": request.message})

    new_intent = await route_intent(request.message)
    last_state = session_state.get("agent_state")
    continuation_states = {"awaiting_clarification", "error", "ambiguous", "missing_target", "missing_entity", "invalid_items"}

    if new_intent == "AMBIGUOUS" and last_state in continuation_states:
        intent = session_state.get("last_intent", "AMBIGUOUS")
    else:
        intent = new_intent

    session_state.update({"history": history, "last_intent": intent})

    if intent == "RESERVATION":
        result = await res_workflow.process_user_input(request.message, session_id, user_id, history)
        session_state.update({"agent_state": result.get("state")})
        if "reply" in result:
            history.append({"role": "assistant", "content": result["reply"]})
            session_state.update({"history": history})

    elif intent == "ORDER":
        result = await order_workflow.process_user_input(request.message, session_id, user_id, history)
        session_state.update({"agent_state": result.get("state")})
        if "reply" in result:
            history.append({"role": "assistant", "content": result["reply"]})
            session_state.update({"history": history})

    elif intent == "QUERY":
        reply = await query_agent.process(request.message)
        result = {"reply": reply, "state": "idle"}

    else:
        result = {
            "reply": "I'm not exactly sure how to help. Are you trying to reassign stock or create an order?",
            "state": "ambiguous"
        }

    elapsed = round(time.time() - start, 2)
    end_ts = datetime.now().strftime("%H:%M:%S")
    reply_preview = result.get("reply", "")[:60].replace("\n", " ")
    print(f"{start_ts}  '{request.message}' AI response: {end_ts} '{reply_preview}' it took {elapsed}s")

    return {"session_id": session_id, "intent": intent, **result}


@router.post("/confirm")
async def confirm_endpoint(
    request: ConfirmRequest,
    current_user: dict = Depends(get_current_user)   # ← FR-SR-10 enforced
):
    start = time.time()
    start_ts = datetime.now().strftime("%H:%M:%S")
    user_id = current_user["username"]

    state = StateFile.load(request.token)
    if not state:
         raise HTTPException(status_code=400, detail="Invalid confirmation token")

    workflow_type = state.get("workflow")

    if workflow_type == "reservation":
        result = await res_workflow.confirm_and_execute(
            token=request.token,
            payload=request.payload,
            session_id=request.session_id,
            user_id=user_id
        )
    elif workflow_type == "order_creation":
        result = await order_workflow.confirm_and_execute(
            token=request.token,
            payload=request.payload,
            session_id=request.session_id,
            user_id=user_id
        )
    else:
        raise HTTPException(status_code=400, detail="Unknown workflow type in state")

    elapsed = round(time.time() - start, 2)
    end_ts = datetime.now().strftime("%H:%M:%S")
    status = result.get("status", result.get("state", "ok"))
    print(f"{start_ts}  'confirm:{request.token[:8]}...' AI response: {end_ts} '{status}' it took {elapsed}s")

    return result
