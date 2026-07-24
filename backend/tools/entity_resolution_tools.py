from knowledge.erp_knowledge import resolve_entity, list_all_entity_names

async def resolve_customer(name: str):
    """Resolve a customer name to an ERP ID."""
    return resolve_entity("customers", name)

async def resolve_product(name: str):
    """Resolve a product name to an ERP product ID."""
    return resolve_entity("products", name)

async def resolve_vendor(name: str):
    """Resolve a vendor name to an ERP vendor ID."""
    return resolve_entity("vendors", name)

def list_customer_names() -> list:
    """Return all known customer names for hint messages."""
    return list_all_entity_names("customers")

def list_vendor_names() -> list:
    """Return all known vendor names for hint messages."""
    return list_all_entity_names("vendors")

def list_product_names() -> list:
    """Return all known product names for hint messages."""
    return list_all_entity_names("products")
