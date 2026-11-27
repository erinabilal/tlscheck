"""Runs every check, stores it, raises alerts. Used by routes and by the timer."""
import os
from concurrent.futures import ThreadPoolExecutor

from apscheduler.schedulers.background import BackgroundScheduler

from backend import crud
from backend.alerts import check_alerts
from checker.service import check_service

_scheduler = None


def check_and_store(service):
    """Check one service, save the result, fire alerts. Never raises."""
    try:
        latest = crud.get_latest_result(service["id"])
        previous_days = ((latest or {}).get("certificate") or {}).get("days_remaining")
        result = check_service(service["host"], service["port"])
        crud.save_result(service["id"], result)
        check_alerts(service, result, previous_days)
        return result
    except Exception as e:  # noqa: BLE001
        return {"status": "error", "error": str(e)}


def run_all_checks():
    services = crud.list_services()
    if services:
        with ThreadPoolExecutor(max_workers=5) as pool:
            list(pool.map(check_and_store, services))


def start_scheduler():
    global _scheduler
    hours = float(os.environ.get("CHECK_INTERVAL_HOURS", "6"))
    _scheduler = BackgroundScheduler()
    _scheduler.add_job(run_all_checks, "interval", hours=hours, id="check_all")
    _scheduler.start()


def stop_scheduler():
    global _scheduler
    if _scheduler:
        _scheduler.shutdown(wait=False)
        _scheduler = None
