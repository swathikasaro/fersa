from cheiai_adapter import tool
from mock_data.erp_adapter import get_erp_adapter
from typing import List, Dict, Any

erp = get_erp_adapter()

@tool(name="list_products", description="Fetch all available products from the ERP.")
async def list_products() -> List[Dict[str, Any]]:
    """List all products in the system."""
    return await erp.get_products()

@tool(name="list_vendors", description="Fetch all available vendors from the ERP.")
async def list_vendors() -> List[Dict[str, Any]]:
    """List all vendors in the system."""
    return await erp.get_vendors()

@tool(name="list_customers", description="Fetch all available customers from the ERP.")
async def list_customers() -> List[Dict[str, Any]]:
    """List all customers in the system."""
    return await erp.get_customers()
