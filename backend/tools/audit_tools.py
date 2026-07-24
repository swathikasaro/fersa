from db.session import db_manager
from db.models import ReservationAuditLog, OrderAuditLog
from knowledge.erp_knowledge import resolve_entity
from typing import Dict, Any, Optional
import json

async def log_audit_event(
    session_id: str,
    user_id: str,
    action: str,
    status: str,
    source_customer: Optional[str] = None,
    target_customer: Optional[str] = None,
    line_id: Optional[str] = None,
    product_id: Optional[str] = None,
    order_ref: Optional[str] = None,
    quantity: Optional[float] = None,
    reason: Optional[str] = None,
    erp_response: Optional[Dict[str, Any]] = None
):
    with db_manager.get_session() as session:
        log_entry = ReservationAuditLog(
            session_id=session_id,
            user_id=user_id,
            action=action,
            status=status,
            source_customer=source_customer,
            target_customer=target_customer,
            line_id=line_id,
            product_id=product_id,
            order_ref=order_ref,
            quantity=quantity,
            reason=reason,
            erp_response=erp_response
        )
        session.add(log_entry)
        session.commit()
    print(f"Audit Logged: {action} | {status} | User: {user_id}")

async def log_order_event(
    session_id: str,
    user_id: str,
    order_type: str,
    status: str,
    order_ref: Optional[str] = None,
    customer_vendor_id: Optional[str] = None,
    reason: Optional[str] = None,
    erp_response: Optional[Dict[str, Any]] = None
):
    with db_manager.get_session() as session:
        log_entry = OrderAuditLog(
            session_id=session_id,
            user_id=user_id,
            order_type=order_type,
            status=status,
            order_ref=order_ref,
            customer_vendor_id=customer_vendor_id,
            reason=reason,
            erp_response=erp_response
        )
        session.add(log_entry)
        session.commit()
    print(f"Order Audit Logged: {order_type} | {status} | User: {user_id}")

def _resolve_product_name(product_id: Optional[str]) -> Optional[str]:
    if not product_id:
        return None
    res = resolve_entity("products", product_id)
    if res["status"] == "resolved":
        return res["entity"]["name"]
    return product_id

def query_order_audit_log(filters: Dict[str, Any] = {}):
    with db_manager.get_session() as session:
        query = session.query(OrderAuditLog)
        if "user_id" in filters:
            query = query.filter(OrderAuditLog.user_id == filters["user_id"])
        if "session_id" in filters:
            query = query.filter(OrderAuditLog.session_id == filters["session_id"])

        results = query.order_by(OrderAuditLog.created_at.desc()).limit(100).all()
        return [
            {
                "id": r.id,
                "created_at": r.created_at.isoformat() if r.created_at else None,
                "action": r.order_type,
                "status": r.status,
                "user_id": r.user_id,
                "session_id": r.session_id,
                "order_ref": r.order_ref,
                "customer_vendor_id": r.customer_vendor_id,
                "reason": r.reason
            } for r in results
        ]

def query_audit_log(filters: Dict[str, Any] = {}):
    with db_manager.get_session() as session:
        query = session.query(ReservationAuditLog)
        if "user_id" in filters:
            query = query.filter(ReservationAuditLog.user_id == filters["user_id"])
        if "session_id" in filters:
            query = query.filter(ReservationAuditLog.session_id == filters["session_id"])
        
        results = query.order_by(ReservationAuditLog.created_at.desc()).limit(100).all()
        return [
            {
                "id": r.id,
                "created_at": r.created_at.isoformat() if r.created_at else None,
                "action": r.action,
                "status": r.status,
                "user_id": r.user_id,
                "session_id": r.session_id,
                "source_customer": r.source_customer,
                "target_customer": r.target_customer,
                "line_id": r.line_id,
                "product_id": r.product_id,
                "product_name": _resolve_product_name(r.product_id),
                "order_ref": r.order_ref,
                "quantity": r.quantity,
                "reason": r.reason
            } for r in results
        ]
