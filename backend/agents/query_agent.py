from agents.qwen_client import call_llm
from tools.product_tools import list_products, list_vendors, list_customers
from tools.erp_reservation_tools import list_reservations_for_customer
import json

QUERY_PROMPT = """
You are the Fersa AI Assistant. You have access to real-time ERP data.
Answer the user's question accurately using only the data provided below.

Available ERP Data:
------------------
CUSTOMERS:
{customer_data}

VENDORS:
{vendor_data}

PRODUCTS:
{product_data}

RESERVATIONS:
{reservation_data}
------------------

Strict Guidelines:
1. If the user asks for a count (e.g., "how many customers"), count the entries in the relevant list above.
2. If the user asks for a list of reservations or products, format it as a clean Markdown table.
3. Do NOT say the data is unavailable if it is clearly listed in the sections above.
4. If the section above is empty (e.g. "[]"), only then say you don't have that information.
5. Identify customers by their name and ID. If they ask about "first customer", resolve to ID CUST-001.
6. If the user asks about products "in" or "for" a specific customer, cross-reference the CUSTOMERS list with the RESERVATIONS list to show what they currently have reserved.
"""

class QueryAgent:
    async def process(self, message: str) -> str:
        # Fetch current data for context
        products = await list_products()
        vendors = await list_vendors()
        customers = await list_customers()
        
        # Simplify data for higher LLM focus
        product_list = [f"- {p['SearchName']} (ID: {p['ItemNumber']}, Price: ${p['SalesPrice']})" for p in products]
        vendor_list = [f"- {v['VendorName']} (ID: {v['VendorAccountNumber']})" for v in vendors]
        customer_list = [f"- {c['OrganizationName']} (ID: {c['CustomerAccount']})" for c in customers]
        
        # Reservations - get all
        reservations = await list_reservations_for_customer(None) # Passing None to get all
        reservation_list = [f"- {r['ReservationId']} (Cust: {r['CustomerAccount']}, Prod: {r['ItemNumber']}, Qty: {r['ReservedQuantity']})" for r in reservations]
        
        prompt = QUERY_PROMPT.format(
            product_data="\n".join(product_list), 
            vendor_data="\n".join(vendor_list),
            customer_data="\n".join(customer_list),
            reservation_data="\n".join(reservation_list) if reservation_list else "[]"
        )
        
        # Diagnostic log (visible in backend terminal)
        print(f"--- QUERY PROMPT SENT ---\n{prompt}\n--- END PROMPT ---")
        
        reply = await call_llm(prompt, [{"role": "user", "content": message}], format="text")
        return reply if reply else "I couldn't retrieve the information right now."
