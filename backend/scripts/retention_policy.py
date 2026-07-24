"""
Audit Log Retention Policy Execution Script

Requirement: NFR-04 (3-Year Retention for PostgreSQL Audit Logs)
Usage: Configure as a weekly cron job (e.g., in Kubernetes CronJob or Crontab)

0 2 * * 0 /home/decoders/Documents/fersa/backend/fenv/bin/python3 /home/decoders/Documents/fersa/backend/scripts/retention_policy.py
"""

import asyncio
from datetime import datetime
from dateutil.relativedelta import relativedelta
from sqlalchemy import text
from db.session import db_manager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 3 Years retention threshold
RETENTION_YEARS = 3

def apply_retention_policy():
    logger.info(f"Starting audit log cleanup (Retention: {RETENTION_YEARS} years)")
    
    # Calculate the cutoff date
    cutoff_date = datetime.utcnow() - relativedelta(years=RETENTION_YEARS)
    cutoff_iso = cutoff_date.isoformat()
    
    logger.info(f"Removing audit logs older than: {cutoff_iso}")

    with db_manager.get_session() as session:
        try:
            # Delete records older than 3 years
            # SQLite uses strings for ISO dates, Postgres handles timestamps
            # This query works safely for both given our ISO strings
            result = session.execute(
                text("DELETE FROM reservation_audit_log WHERE created_at < :cutoff"),
                {"cutoff": cutoff_date}
            )
            session.commit()
            logger.info(f"Successfully deleted {result.rowcount} old audit records.")
        except Exception as e:
            session.rollback()
            logger.error(f"Failed to clean audit logs: {e}")

if __name__ == "__main__":
    apply_retention_policy()
