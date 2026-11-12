from apscheduler.schedulers.background import BackgroundScheduler
from database import SessionLocal
from services.order_service import scan_timeout_order

def task_scan():
    db = SessionLocal()
    try:
        scan_timeout_order(db)
    finally:
        db.close()

def start_scheduler():
    scheduler = BackgroundScheduler()
    scheduler.add_job(task_scan, "interval", minutes=1, id="order_timeout_scan")
    scheduler.start()
    return scheduler
