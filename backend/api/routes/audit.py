from fastapi import APIRouter, Query, Depends
from tools.audit_tools import query_audit_log, query_order_audit_log
from typing import Optional
from api.middleware.auth import get_current_user

router = APIRouter()

@router.get("")
async def get_audit_logs(
    user_id: Optional[str] = Query(None),
    session_id: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    filters = {}
    if user_id:
        filters["user_id"] = user_id
    if session_id:
        filters["session_id"] = session_id

    res_logs = query_audit_log(filters)
    order_logs = query_order_audit_log(filters)
    merged = sorted(res_logs + order_logs, key=lambda x: x["created_at"] or "", reverse=True)
    return {"logs": merged}
