import json
import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid

class BaseERPAdapter(ABC):
    @abstractmethod
    async def get_customers(self) -> List[Dict[str, Any]]: ...

    @abstractmethod
    async def get_products(self) -> List[Dict[str, Any]]: ...

    @abstractmethod
    async def get_vendors(self) -> List[Dict[str, Any]]: ...

    @abstractmethod
    async def get_reservation_lines(self, customer_id: Optional[str] = None, filters: Dict[str, Any] = {}) -> List[Dict[str, Any]]: ...

    @abstractmethod
    async def release_reservation_lines(self, lines: List[Dict[str, Any]]) -> Dict[str, Any]: ...

    @abstractmethod
    async def reassign_reservation_lines(self, lines: List[Dict[str, Any]], target_customer_id: str) -> Dict[str, Any]: ...

    @abstractmethod
    async def create_sales_order(self, payload: Dict[str, Any]) -> Dict[str, Any]: ...

    @abstractmethod
    async def create_purchase_order(self, payload: Dict[str, Any]) -> Dict[str, Any]: ...

class MockERPAdapter(BaseERPAdapter):
    def __init__(self, data_dir: str = None):
        if data_dir is None:
            data_dir = str(Path(__file__).resolve().parent)
        os.makedirs(data_dir, exist_ok=True)
        self.data_dir = data_dir
        self.customers_path = os.path.join(data_dir, "customers.json")
        self.products_path = os.path.join(data_dir, "products.json")
        self.vendors_path = os.path.join(data_dir, "vendors.json")
        self.reservations_path = os.path.join(data_dir, "reservations.json")
        self.orders_path = os.path.join(data_dir, "orders.json")

        if not os.path.exists(self.orders_path):
            with open(self.orders_path, "w") as f:
                json.dump([], f)

    def _load_data(self, path: str) -> List[Dict[str, Any]]:
        with open(path, "r") as f:
            return json.load(f)

    def _save_data(self, path: str, data: List[Dict[str, Any]]):
        with open(path, "w") as f:
            json.dump(data, f, indent=2)


    async def get_customers(self) -> List[Dict[str, Any]]:
        return self._load_data(self.customers_path)

    async def get_products(self) -> List[Dict[str, Any]]:
        return self._load_data(self.products_path)

    async def get_vendors(self) -> List[Dict[str, Any]]:
        return self._load_data(self.vendors_path)

    async def get_reservation_lines(self, customer_id: Optional[str] = None, filters: Dict[str, Any] = {}) -> List[Dict[str, Any]]:
        reservations = self._load_data(self.reservations_path)
        reservations = [r for r in reservations if r.get("Status") != "released"]
        if customer_id:
            reservations = [r for r in reservations if r["CustomerAccount"] == customer_id]
        
        # Apply filters
        if "product_id" in filters:
            reservations = [r for r in reservations if r["ItemNumber"] == filters["product_id"]]
        if "order_number" in filters:
            reservations = [r for r in reservations if r["OrderNumber"] == filters["order_number"]]
        if "start_date" in filters:
            reservations = [r for r in reservations if r["ReservationDate"] >= filters["start_date"]]
        if "end_date" in filters:
            reservations = [r for r in reservations if r["ReservationDate"] <= filters["end_date"]]
        
        return reservations

    async def release_reservation_lines(self, lines: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Expects lines to be a list of {'line_id': str, 'quantity': int}
        Supports partial release by splitting lines.
        """
        reservations = self._load_data(self.reservations_path)
        released_info = []
        
        for requested in lines:
            line_id = requested['line_id']
            qty_to_release = requested['quantity']
            
            for res in reservations:
                if res["ReservationId"] == line_id:
                    original_qty = res["ReservedQuantity"]
                    if qty_to_release >= original_qty:
                        # Full release
                        res["Status"] = "released"
                        released_info.append({"id": line_id, "qty": original_qty})
                    else:
                        # Partial release - split the line
                        res["ReservedQuantity"] -= qty_to_release
                        # We don't necessarily create a new 'released' line object in mock json
                        # but we track the success
                        released_info.append({"id": line_id, "qty": qty_to_release, "partial": True})
                    break
        
        self._save_data(self.reservations_path, reservations)
        return {
            "success": True,
            "released": released_info
        }

    async def reassign_reservation_lines(self, lines: List[Dict[str, Any]], target_customer_id: str) -> Dict[str, Any]:
        """
        Expects lines to be a list of {'line_id': str, 'quantity': int}
        Supports partial reassign by splitting source lines and creating new ones.
        """
        reservations = self._load_data(self.reservations_path)
        reassigned_info = []
        new_reservations = []
        
        for requested in lines:
            line_id = requested['line_id']
            qty_to_move = requested['quantity']
            
            for res in reservations:
                if res["ReservationId"] == line_id:
                    original_qty = res["ReservedQuantity"]
                    
                    if qty_to_move >= original_qty:
                        # Full move
                        res["CustomerAccount"] = target_customer_id
                        res["Status"] = "reserved"
                        reassigned_info.append({"id": line_id, "qty": original_qty})
                    else:
                        # Partial move - Split
                        res["ReservedQuantity"] -= qty_to_move
                        
                        # Create new line for target
                        new_line = res.copy()
                        new_line["ReservationId"] = f"RES-S{str(uuid.uuid4())[:4].upper()}"
                        new_line["CustomerAccount"] = target_customer_id
                        new_line["ReservedQuantity"] = qty_to_move
                        new_line["Status"] = "reserved"
                        new_reservations.append(new_line)
                        
                        reassigned_info.append({"id": line_id, "new_id": new_line["ReservationId"], "qty": qty_to_move, "partial": True})
                    break
        
        reservations.extend(new_reservations)
        self._save_data(self.reservations_path, reservations)
        return {
            "success": True,
            "reassigned": reassigned_info,
            "target": target_customer_id
        }

    async def create_sales_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        orders = self._load_data(self.orders_path)
        order_id = f"SO-{len(orders) + 5000}"
        new_order = {
            "SalesOrderNumber": order_id,
            "OrderAccount": payload.get("customer_id"),
            "SalesOrderLines": payload.get("items", []),
            "CreatedDateTime": datetime.now().isoformat(),
            "SalesOrderStatus": "Draft"
        }
        orders.append(new_order)
        self._save_data(self.orders_path, orders)
        return {"success": True, "order_id": order_id, "data": new_order}

    async def create_purchase_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        orders = self._load_data(self.orders_path)
        order_id = f"PO-{len(orders) + 9000}"
        new_order = {
            "PurchaseOrderNumber": order_id,
            "VendorAccountNumber": payload.get("vendor_id"),
            "PurchaseOrderLines": payload.get("items", []),
            "CreatedDateTime": datetime.now().isoformat(),
            "PurchaseOrderStatus": "Draft"
        }
        orders.append(new_order)
        self._save_data(self.orders_path, orders)
        return {"success": True, "order_id": order_id, "data": new_order}

def get_erp_adapter() -> BaseERPAdapter:
    return MockERPAdapter()
