from agents.qwen_client import call_llm
from tools.entity_resolution_tools import resolve_customer, resolve_product, list_customer_names
from tools.erp_reservation_tools import list_reservations_for_customer, validate_selected_products
from typing import Dict, Any, List, Optional
import uuid
import json

SYSTEM_PROMPT = """
Extract reservation intent as JSON with this exact structure:
{
  "intent": "release" | "reassign" | "list" | "unknown",
  "source_customer": "customer name as string",
  "target_customer": "customer name as string",
  "products": ["product name as string"],
  "order_number": "SO order if mentioned",
  "start_date": "YYYY-MM-DD",
  "end_date": "YYYY-MM-DD",
  "is_complete": true | false
}

Rules:
- Always identify source_customer
- target_customer is required for reassign
- Each product in products array must be a plain string, NOT an object
- Vague terms like "some", "few", "items", "products" → empty products array
- start_date and end_date only if user explicitly mentions dates
- is_complete: true when source + (target for reassign) + at least one product known
- When listing, respond with Markdown table: columns Reservation ID, Product, Quantity, Order
Respond ONLY with the JSON object. No extra text.
"""

class ReservationAgent:
    def __init__(self):
        self.name = "Reservation Agent"
        self._product_cache: Dict[str, Any] = {}

    async def _resolve_product_cached(self, item_number: str) -> Dict[str, Any]:
        if item_number not in self._product_cache:
            self._product_cache[item_number] = await resolve_product(item_number)
        return self._product_cache[item_number]

    async def handle_message(self, message: str, session_id: str, user_id: str, history: List[Dict[str, str]] = None) -> Dict[str, Any]:
        # 1. Extraction via Qwen
        messages = history if history else [{"role": "user", "content": message}]
        extraction = await call_llm(SYSTEM_PROMPT, messages)
        
        if not extraction or extraction.get("intent") == "unknown":
            return {
                "reply": "I'm not sure what you want to do with reservations. Could you please clarify if you want to release or reassign stock?",
                "state": "awaiting_clarification"
            }

        # 2. Entity Resolution
        source_name = extraction.get("source_customer")
        target_name = extraction.get("target_customer")
        product_names = extraction.get("products", [])
        
        source_res = await resolve_customer(source_name) if source_name else {"status": "not_found"}
        target_res = await resolve_customer(target_name) if target_name else {"status": "not_found"}
        
        # Check for ambiguity or missing info
        if source_res["status"] == "not_found" and source_name:
            available = list_customer_names()
            hint = f" Available customers: {', '.join(available)}." if available else ""
            return {"reply": f"I couldn't find a customer named '{source_name}'.{hint}", "state": "error"}
        if source_res["status"] == "ambiguous":
            candidates = ", ".join([c['name'] for c in source_res['candidates']])
            return {"reply": f"I found multiple customers matching '{source_name}': {candidates}. Which one did you mean?", "state": "ambiguous"}

        if extraction["intent"] == "reassign":
            if not target_name:
                return {"reply": "Which customer should I reassign the stock to?", "state": "missing_target"}
            if target_res["status"] == "not_found":
                available = list_customer_names()
                hint = f" Available customers: {', '.join(available)}." if available else ""
                return {"reply": f"I couldn't find the target customer '{target_name}'.{hint}", "state": "error"}
            if target_res["status"] == "ambiguous":
                candidates = ", ".join([c['name'] for c in target_res['candidates']])
                return {"reply": f"I found multiple customers matching '{target_name}': {candidates}. Which one did you mean?", "state": "ambiguous"}

        source_id = source_res.get("id")
        target_id = target_res.get("id")

        # Resolve products mentioned
        resolved_product_ids = []
        for p_name in product_names:
            p_res = await resolve_product(p_name)
            if p_res["status"] == "resolved":
                resolved_product_ids.append(p_res["id"])

        # 3&4. Fetch Reservations and Validate
        reservations = await list_reservations_for_customer(
            source_id, 
            order_number=extraction.get("order_number"),
            start_date=extraction.get("start_date"),
            end_date=extraction.get("end_date")
        )
        
        if not reservations:
            customer_label = source_res['entity']['name'] if "entity" in source_res else (source_id if source_id else "this customer")
            return {"reply": f"I couldn't find any active reservations for {customer_label} within the specified criteria.", "state": "no_data"}

        # Handle 'list' intent — return reservation data without confirmation
        if extraction["intent"] == "list":
            header = "| Reservation ID | Product | Quantity | Order |\n| :--- | :--- | :--- | :--- |"
            rows = []
            for r in reservations:
                p_res = await self._resolve_product_cached(r['ItemNumber'])
                p_name = p_res['entity']['name'] if p_res['status'] == 'resolved' else "Unknown Product"
                
                rows.append(f"| {r['ReservationId']} | {p_name} | {r['ReservedQuantity']} | {r.get('OrderNumber', 'N/A')} |")
            
            customer_label = source_res['entity']['name'] if "entity" in source_res else (source_id if source_id else "all customers")
            reply = f"Here are the active reservations for **{customer_label}**:\n\n{header}\n" + "\n".join(rows)

            preview_payload = {
                "action": "list",
                "entity": {"id": source_id, "name": source_res['entity']['name'] if "entity" in source_res else customer_label},
                "moving_lines": [
                    {
                        "line_id": r['ReservationId'],
                        "product_id": r['ItemNumber'],
                        "product_name": (await self._resolve_product_cached(r['ItemNumber']))['entity']['name'],
                        "quantity": r['ReservedQuantity'],
                        "order_number": r.get('OrderNumber', 'N/A'),
                        "date": r.get('ReservationDate', 'N/A')
                    } for r in reservations
                ]
            }
            
            return {"reply": reply, "preview_payload": preview_payload, "state": "idle"}

        valid_ids, invalid_ids = validate_selected_products(resolved_product_ids, reservations)
        
        # 5. Build Preview Payload
        # If user named specific products, we filter the moving list. 
        # If they didn't name products, we show all (to be selected by the user in the UI)
        raw_moving_lines = []
        if product_names:
            raw_moving_lines = [r for r in reservations if r["ItemNumber"] in valid_ids]
            untouched_count = len(reservations) - len(raw_moving_lines)
        else:
            raw_moving_lines = reservations # Show all as potential move items
            untouched_count = 0

        # Map the fields for the Frontend UI (ConfirmationModal)
        moving_lines = []
        for r in raw_moving_lines:
            p_res = await self._resolve_product_cached(r['ItemNumber'])
            p_name = p_res['entity']['name'] if p_res['status'] == 'resolved' else r['ItemNumber']
            
            moving_lines.append({
                "line_id": r['ReservationId'],
                "product_name": p_name,
                "quantity": r['ReservedQuantity'],
                "order_ref": r.get('OrderNumber', 'N/A'),
                "item_number": r['ItemNumber'] # keep for internal use
            })

        # Generate a simulation of a signed token (JWT would go here)
        token = str(uuid.uuid4())
        
        preview_payload = {
            "token": token,
            "action": extraction["intent"],
            "from_customer": {"id": source_id, "name": source_res["entity"]["name"]},
            "to_customer": {"id": target_id, "name": target_res["entity"]["name"]} if target_id else None,
            "moving_lines": moving_lines,
            "untouched_count": untouched_count,
            "invalid_product_names": [p_name for p_name, p_id in zip(product_names, resolved_product_ids) if p_id in invalid_ids]
        }

        # Response construction
        reply = f"I've found {len(moving_lines)} reservation lines for {source_res['entity']['name']}."
        if extraction["intent"] == "reassign":
            reply += f" Ready to reassign them to {target_res['entity']['name']}."
        else:
            reply += " Ready to release them."
            
        if preview_payload["invalid_product_names"]:
            reply += f" Note: I couldn't find reservations for: {', '.join(preview_payload['invalid_product_names'])}."

        return {
            "reply": reply + " Please confirm the details below.",
            "preview_payload": preview_payload,
            "state": "awaiting_confirmation"
        }
