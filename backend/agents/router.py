import re

async def route_intent(message: str) -> str:
    msg = message.lower().strip()

    reservation_kw = [
        "reassign", "release", "move stock", "transfer stock",
        "reservation", "reserved", "locked quantity", "list reservation",
        "show reserved", "reserved by", "what items does", "inventory move",
        "reallocate", "allocation",
    ]
    order_kw = [
        "create order", "sales order", "purchase order", "new so", "new po",
        "buy from", "sell to", "place order", "new order",
        "po for", "so for", "order 10", "order 5", "order 20",
    ]
    query_kw = [
        "how many", "list customers", "list vendors", "list products",
        "list all", "total products", "tell me about", "show me all",
        "available stock", "show all",
    ]

    for kw in reservation_kw:
        if kw in msg:
            return "RESERVATION"

    for kw in order_kw:
        if kw in msg:
            return "ORDER"

    for kw in query_kw:
        if kw in msg:
            return "QUERY"

    return "AMBIGUOUS"
