from agents.qwen_client import call_llm
from tools.entity_resolution_tools import resolve_customer, resolve_product, resolve_vendor, list_customer_names, list_vendor_names, list_product_names
from typing import Dict, Any, List, Optional
import uuid

SYSTEM_PROMPT = """
You are the Order Management AI for Fersa ERP. Your job is to extract order details from user messages.
You must distinguish between Sales Orders (selling to a Customer) and Purchase Orders (buying from a Vendor).

You must extract the order details into the following JSON format:
{
    "order_type": "sales_order" | "purchase_order" | "unknown",
    "customer_name": "name of the customer (only for sales orders)",
    "vendor_name": "name of the vendor (only for purchase orders)",
    "items": [
        {
          "product_name": "description of product",
          "quantity": 0,
          "price": 0.0
        }
    ],
    "delivery_date": "YYYY-MM-DD",
    "pricing_condition": "e.g. Net 30, COD",
    "is_complete": true | false
}

Rules:
1. If the user says "PO", "Purchase Order", or "buy from", set order_type to "purchase_order" and extract the vendor.
2. If the user says "Sales Order", "Sell to", or "Create order for", set order_type to "sales_order" and extract the customer.
3. If an entity is mentioned after "from" or "for" in a PO context, it is the VENDOR.
4. If the customer or vendor name is mentioned but not in your knowledge, mark them as "[NEW] <Name>".
5. For each item, extract quantity and price if mentioned. Default price to 0.0 if not found.
6. Extract delivery_date and pricing_condition. If they are not explicitly mentioned in the user's input, do NOT guess or provide defaults. Leave them as null or missing.
7. is_complete should be true only if you have:
   - Order Type
   - Customer name (for SO) or Vendor name (for PO)
   - At least one item with a quantity.
7. Respond ONLY with the JSON object.
"""

class OrderAgent:
    def __init__(self):
        self.name = "Order Agent"

    async def handle_message(self, message: str, session_id: str, user_id: str, history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        messages = history if history else [{"role": "user", "content": message}]
        extraction = await call_llm(SYSTEM_PROMPT, messages)
        
        if not extraction or extraction.get("order_type") == "unknown":
            return {
                "reply": "Agent — FR-OC-01 Intent Recognition\nI'm ready to help you create an order. To get started, tell me which customer or vendor it's for and the list of products.",
                "state": "awaiting_clarification"
            }

        order_type = extraction["order_type"]
        items = extraction.get("items", [])
        
        # 1. Resolve Main Entity (Customer or Vendor)
        entity_res = None
        entity_name = extraction.get("customer_name") if order_type == "sales_order" else extraction.get("vendor_name")
        
        if not entity_name:
            return {"reply": f"Agent — FR-OC-04 Clarification\nWhich {'customer' if order_type == 'sales_order' else 'vendor'} is this for?", "state": "missing_entity"}

        # Handle [NEW] tag from LLM
        is_new_entity = "[NEW]" in entity_name
        clean_entity_name = entity_name.replace("[NEW]", "").strip()

        if is_new_entity:
            entity_res = {
                "status": "resolved",
                "id": "NEW-ENTITY",
                "entity": {"name": clean_entity_name}
            }
        else:
            if order_type == "sales_order":
                entity_res = await resolve_customer(clean_entity_name)
            else:
                entity_res = await resolve_vendor(clean_entity_name)

            if entity_res["status"] == "not_found":
                # Show available names so user can correct
                if order_type == "sales_order":
                    available = list_customer_names()
                else:
                    available = list_vendor_names()
                hint = f" Available: {', '.join(available)}." if available else ""
                return {"reply": f"Agent — FR-OC-04 Entity Resolution\nI couldn't find '{clean_entity_name}'.{hint}", "state": "error"}
            
            if entity_res["status"] == "ambiguous":
                candidates = ", ".join([c['name'] for c in entity_res['candidates']])
                return {"reply": f"Agent — FR-OC-04 Entity Resolution\nI found multiple matches for '{clean_entity_name}': {candidates}. Which one did you mean?", "state": "ambiguous"}

        # 2. Resolve Items
        resolved_items = []
        invalid_items = []
        
        for item in items:
            p_res = await resolve_product(item["product_name"])
            if p_res["status"] == "resolved":
                # Auto-populate price from ERP if not specified or if zero
                erp_price = p_res["entity"].get("price", 0.0)
                final_price = item["price"] if item["price"] > 0 else erp_price
                
                resolved_items.append({
                    "product_id": p_res["id"],
                    "product_name": p_res["entity"]["name"],
                    "quantity": item["quantity"],
                    "price": final_price
                })
            else:
                invalid_items.append(item["product_name"])

        if not resolved_items:
            available = list_product_names()
            hint = f" Some available products include: {', '.join(available[:5])}..." if available else ""
            return {"reply": f"Agent — FR-OC-04 Clarification\nI couldn't identify any valid products in your request.{hint} Please specify the product names more clearly.", "state": "invalid_items"}

        # 3. Handle FR-OC-05 Missing Field Prompting (Delivery Date Only)
        delivery_date = extraction.get("delivery_date")
        pricing_condition = extraction.get("pricing_condition") or "Standard"

        if not delivery_date:
            return {
                "reply": "Agent — FR-OC-05 Clarification\nI've resolved the customer and products, but the **Delivery Date** is missing. \n\nPlease specify the delivery date to proceed.",
                "state": "awaiting_clarification",
                "preview_payload": {
                    "action": "clarify_fields",
                    "options": []
                }
            }

        # 3. Build Preview Payload
        preview_payload = {
            "token": str(uuid.uuid4()),
            "action": "create_order",
            "order_type": order_type,
            "entity": {"id": entity_res["id"], "name": entity_res["entity"]["name"]},
            "items": resolved_items,
            "delivery_date": delivery_date,
            "pricing_condition": pricing_condition,
            "total_lines": len(resolved_items),
            "invalid_names": invalid_items
        }

        entity_label = "Customer" if order_type == "sales_order" else "Vendor"
        reply = f"I've prepared a {order_type.replace('_', ' ')} for {entity_res['entity']['name']} with {len(resolved_items)} items."
        
        if invalid_items:
            reply += f" Note: I couldn't find: {', '.join(invalid_items)}."

        return {
            "reply": f"Agent — FR-OC-06 Confirmation\n{reply} Please review the order terms and confirm.",
            "preview_payload": preview_payload,
            "state": "awaiting_confirmation"
        }

