from cheiai_adapter import tool
from mock_data.erp_adapter import get_erp_adapter
from tools.audit_tools import log_order_event
from typing import List, Dict, Any

erp = get_erp_adapter()

@tool(name="create_order", description="Create a Sales Order or Purchase Order in the ERP system.")
async def execute_order_creation(
    session_id: str,
    user_id: str,
    order_type: str,
    entity_id: str,
    items: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    Creates an order in the mock ERP with detailed line-level reporting.
    """
    
    # Simulate DB write / ERP API call
    payload = {
        "customer_id" if order_type == "sales_order" else "vendor_id": entity_id,
        "items": items
    }
    
    if order_type == "sales_order":
        result = await erp.create_sales_order(payload)
    else:
        result = await erp.create_purchase_order(payload)
    
    if result["success"]:
        line_results = []
        for item in items:
            line_results.append({
                "order_ref": result["order_id"],
                "product": item.get("product_name", "Unknown Product"),
                "quantity": item.get("quantity", 0),
                "status": "SUCCESS",
                "message": "Item added to order"
            })

        # Log for audit (FR-OC-10)
        await log_order_event(
            session_id=session_id,
            user_id=user_id,
            order_type=order_type.upper(),
            status="SUCCESS",
            order_ref=result["order_id"],
            customer_vendor_id=entity_id,
            reason="Order created via AI Assistant",
            erp_response=result
        )
        
        return {
            "status": "completed",
            "order_id": result["order_id"],
            "order_type": order_type,
            "line_results": line_results,
            "message": f"Successfully created {order_type.replace('_', ' ')}: {result['order_id']}"
        }
    else:
        return {
            "status": "failed",
            "reason": result.get("error", "Unknown ERP error during creation")
        }
