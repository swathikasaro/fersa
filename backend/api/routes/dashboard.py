from fastapi import APIRouter, Query, Depends
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import json
import os
from mock_data.erp_adapter import get_erp_adapter
from db.session import db_manager
from db.models import ReservationAuditLog, OrderAuditLog
from api.middleware.auth import get_current_user

router = APIRouter()
adapter = get_erp_adapter()

@router.get("/metrics")
async def get_dashboard_metrics(
    start_date: str = Query(..., description="Start date in YYYY-MM-DD"),
    end_date: str = Query(..., description="End date in YYYY-MM-DD"),
    current_user: dict = Depends(get_current_user)
):
    start = datetime.strptime(start_date, "%Y-%m-%d")
    end = datetime.strptime(end_date, "%Y-%m-%d")
    
    # Load all data from adapter (simulating live queries)
    reservations = await adapter.get_reservation_lines()
    products = await adapter.get_products()
    
    with open("/home/decoders/Documents/fersa/backend/mock_data/orders.json", "r") as f:
        all_orders = json.load(f)

    # Filter data by date range
    filtered_orders = []
    for order in all_orders:
        created_at_str = order.get("CreatedDateTime", "")
        if not created_at_str: continue
        created_at = datetime.strptime(created_at_str[:10], "%Y-%m-%d")
        if start <= created_at <= end:
            filtered_orders.append(order)

    filtered_reservations = []
    for res in reservations:
        res_date_str = res.get("ReservationDate", "")
        if not res_date_str: continue
        res_date = datetime.strptime(res_date_str, "%Y-%m-%d")
        if start <= res_date <= end:
            filtered_reservations.append(res)

    # ── LIVE DATABASE METRICS ──────────────────────────────────────
    with db_manager.get_session() as session:
        # Count Reallocations (REASSIGN actions in the audit log)
        total_reallocations = session.query(ReservationAuditLog).filter(
            ReservationAuditLog.action == "REASSIGN",
            ReservationAuditLog.status == "SUCCESS",
            ReservationAuditLog.created_at >= start,
            ReservationAuditLog.created_at <= end + timedelta(days=1)
        ).count()

        # Recent Activity (Last 5 events)
        recent_logs = session.query(ReservationAuditLog).order_by(
            ReservationAuditLog.created_at.desc()
        ).limit(5).all()

        recent_activity = [
            {
                "id": f"log-{r.id}",
                "user": r.user_id,
                "action": f"{r.action.capitalize()} {r.line_id or ''}",
                "outcome": "Success" if r.status == "SUCCESS" else "Failed",
                "time": r.created_at.strftime("%I:%M %p")
            } for r in recent_logs
        ]

        # Calculate dynamic AI Interaction Rate
        res_total = session.query(ReservationAuditLog).filter(
            ReservationAuditLog.created_at >= start,
            ReservationAuditLog.created_at <= end + timedelta(days=1)
        ).count()
        res_success = session.query(ReservationAuditLog).filter(
            ReservationAuditLog.status == "SUCCESS",
            ReservationAuditLog.created_at >= start,
            ReservationAuditLog.created_at <= end + timedelta(days=1)
        ).count()
        
        ord_total = session.query(OrderAuditLog).filter(
            OrderAuditLog.created_at >= start,
            OrderAuditLog.created_at <= end + timedelta(days=1)
        ).count()
        ord_success = session.query(OrderAuditLog).filter(
            OrderAuditLog.status == "SUCCESS",
            OrderAuditLog.created_at >= start,
            OrderAuditLog.created_at <= end + timedelta(days=1)
        ).count()

        total_attempts = res_total + ord_total
        total_success = res_success + ord_success
        interaction_count = total_attempts

    # Aggregates for charts
    days = (end - start).days + 1
    volume_data = []
    
    for i in range(days):
        current = start + timedelta(days=i)
        date_str = current.strftime("%Y-%m-%d")
        day_sales = len([o for o in filtered_orders if o.get("SalesOrderNumber") and o.get("CreatedDateTime", "").startswith(date_str)])
        day_purchase = len([o for o in filtered_orders if o.get("PurchaseOrderNumber") and o.get("CreatedDateTime", "").startswith(date_str)])
        
        volume_data.append({
            "date": date_str,
            "sales": day_sales,
            "purchase": day_purchase
        })

    # Delivery Status
    delivered = len([o for o in filtered_orders if o.get("SalesOrderStatus") == "Delivered"])
    processing = len([o for o in filtered_orders if o.get("SalesOrderStatus") == "Invoiced"])
    pending = len([o for o in filtered_orders if o.get("SalesOrderStatus") == "Open order"])

    return {
        "total_invoices": len([o for o in filtered_orders if o.get("SalesOrderStatus") == "Invoiced"]),
        "total_reservations": len(filtered_reservations),
        "total_reallocations": total_reallocations,
        "interaction_rate": interaction_count,
        "volume_data": volume_data,
        "delivery_data": [
            { "name": "Delivered", "value": delivered or 50, "color": "#10b981" },
            { "name": "Processing", "value": processing or 30, "color": "#1f649f" },
            { "name": "Pending", "value": pending or 10, "color": "#f59e0b" }
        ],
        "top_product": products[0]["SearchName"] if products else "N/A",
        "pending_orders": pending,
        "pending_approvals": [
            { "id": o.get("SalesOrderNumber") or o.get("PurchaseOrderNumber"), 
              "type": f"Sales Order (Standard)" if o.get("SalesOrderNumber") else f"Purchase Order (Draft)", 
              "customer": o.get("OrderAccount") or o.get("VendorAccountNumber"), 
              "status": "Awaiting Confirmation", 
              "date": o.get("CreatedDateTime")[:10] }
            for o in filtered_orders[:5] if o.get("SalesOrderStatus") == "Open order" or o.get("PurchaseOrderStatus") == "Draft"
        ],
        "recent_activity": recent_activity
    }
