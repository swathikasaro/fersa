"""
ERP Reservation Tools — decorated with @tool for CheiAI compatibility.
"""
from cheiai_adapter import tool
from mock_data.erp_adapter import get_erp_adapter
from tools.audit_tools import log_audit_event
from typing import List, Dict, Any, Optional, Tuple
from tools.entity_resolution_tools import resolve_product

erp = get_erp_adapter()


@tool(name="list_reservations", description="Fetch all active reservation lines for a customer, with optional filters.")
async def list_reservations_for_customer(
    customer_id: str,
    product_id: Optional[str] = None,
    order_number: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
) -> List[Dict[str, Any]]:
    filters = {}
    if product_id:
        filters["product_id"] = product_id
    if order_number:
        filters["order_number"] = order_number
    if start_date:
        filters["start_date"] = start_date
    if end_date:
        filters["end_date"] = end_date
    return await erp.get_reservation_lines(customer_id, filters)


@tool(name="validate_products", description="Validate which selected products have actual reservations for the customer.")
def validate_selected_products(
    selected_ids: List[str],
    customer_reservations: List[Dict[str, Any]]
) -> Tuple[List[str], List[str]]:
    reserved_ids = {line["ItemNumber"] for line in customer_reservations}
    valid = [p for p in selected_ids if p in reserved_ids]
    invalid = [p for p in selected_ids if p not in reserved_ids]
    return valid, invalid


@tool(name="execute_saga", description="Execute the release-and-reassign Saga with partial quantity support.")
async def execute_release_and_reassign(
    session_id: str,
    user_id: str,
    source_customer_id: str,
    target_customer_id: str,
    lines: List[Dict[str, Any]] # List of {'line_id', 'quantity'}
) -> Dict[str, Any]:
    """
    Saga Execution Pattern with Partial Support:
      Phase 1: Release each line (or partial) from source.
      Phase 2: Reassign each released line (or partial) to target.
    """
    line_results = []
    
    # ── PHASE 1: RELEASE ──────────────────────────────────────────
    result = await erp.release_reservation_lines(lines)
    
    # Log individual lines in audit
    all_source_lines = await erp.get_reservation_lines(source_customer_id)
    
    # ── PHASE 2: REASSIGN ─────────────────────────────────────────
    # In this mock/prototype, we do reassign as well
    reassign_result = await erp.reassign_reservation_lines(lines, target_customer_id) if result["success"] else {"success": False}
    
    for line_req in lines:
        line_detail = next((l for l in all_source_lines if l["ReservationId"] == line_req['line_id']), None)
        p_res = await resolve_product(line_detail["ItemNumber"]) if line_detail else {"status": "error"}
        p_name = p_res["entity"]["name"] if p_res["status"] == "resolved" else (line_detail["ItemNumber"] if line_detail else "Unknown")

        status = "SUCCESS" if reassign_result["success"] else "FAILED"
        
        line_results.append({
            "order_ref": line_req['line_id'],
            "product": p_name,
            "quantity": line_req['quantity'],
            "status": status,
            "message": "Reassigned successfully" if status == "SUCCESS" else "ERP reassignment failed"
        })

        await log_audit_event(
            session_id=session_id,
            user_id=user_id,
            action="REASSIGN",
            status=status,
            source_customer=source_customer_id,
            target_customer=target_customer_id,
            line_id=line_req['line_id'],
            product_id=line_detail["ItemNumber"] if line_detail else None,
            quantity=line_req['quantity'],
            erp_response=reassign_result
        )

    return {
        "status": "completed" if reassign_result["success"] else "failed",
        "total_requested": len(lines),
        "line_results": line_results,
        "message": f"{len(lines)} lines processed."
    }


@tool(name="execute_release", description="Execute the release-only reservation operation.")
async def execute_release_only(
    session_id: str,
    user_id: str,
    source_customer_id: str,
    lines: List[Dict[str, Any]]
) -> Dict[str, Any]:
    result = await erp.release_reservation_lines(lines)
    
    line_results = []
    all_source_lines = await erp.get_reservation_lines(source_customer_id)
    
    for line_req in lines:
        line_detail = next((l for l in all_source_lines if l["ReservationId"] == line_req['line_id']), None)
        p_res = await resolve_product(line_detail["ItemNumber"]) if line_detail else {"status": "error"}
        p_name = p_res["entity"]["name"] if p_res["status"] == "resolved" else (line_detail["ItemNumber"] if line_detail else "Unknown")

        status = "SUCCESS" if result["success"] else "FAILED"
        
        line_results.append({
            "order_ref": line_req['line_id'],
            "product": p_name,
            "quantity": line_req['quantity'],
            "status": status,
            "message": "Released successfully" if status == "SUCCESS" else "ERP release failed"
        })

        await log_audit_event(
            session_id=session_id,
            user_id=user_id,
            action="RELEASE",
            status=status,
            source_customer=source_customer_id,
            line_id=line_req['line_id'],
            product_id=line_detail["ItemNumber"] if line_detail else None,
            quantity=line_req['quantity'],
            erp_response=result
        )

    return {
        "status": "completed" if result["success"] else "failed",
        "line_results": line_results,
        "message": f"{len(lines)} lines successfully released."
    }
