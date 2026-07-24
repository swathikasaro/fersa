from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class ReservationAuditLog(Base):
    __tablename__ = 'reservation_audit_log'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), nullable=False)
    user_id = Column(String(64), nullable=False)
    action = Column(String(20), nullable=False)  # RELEASE|REASSIGN|COMPENSATE
    source_customer = Column(String(20))
    target_customer = Column(String(20))
    line_id = Column(String(30))
    product_id = Column(String(30))
    order_ref = Column(String(30))
    quantity = Column(Float)
    status = Column(String(10), nullable=False)  # SUCCESS|FAILED
    reason = Column(Text)
    erp_response = Column(JSON)
    created_at = Column(DateTime, nullable=False, default=datetime.now)

class OrderAuditLog(Base):
    __tablename__ = 'order_audit_log'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(64), nullable=False)
    user_id = Column(String(64), nullable=False)
    order_type = Column(String(20), nullable=False)  # SALES_ORDER | PURCHASE_ORDER
    order_ref = Column(String(30))
    customer_vendor_id = Column(String(30))
    status = Column(String(10), nullable=False)  # SUCCESS | FAILED
    reason = Column(Text)
    erp_response = Column(JSON)
    created_at = Column(DateTime, nullable=False, default=datetime.now)

class PendingConfirmation(Base):
    __tablename__ = 'pending_confirmations'
    
    token = Column(String(512), primary_key=True)
    payload = Column(JSON, nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.now)
    expires_at = Column(DateTime, nullable=False)
    used = Column(Integer, nullable=False, default=0)
