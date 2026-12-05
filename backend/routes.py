"""API endpoints."""
import sqlite3
from typing import List

from fastapi import APIRouter, BackgroundTasks, HTTPException

from backend import crud
from backend.models import ServiceCreate, ServiceOut
from backend.scheduler import check_and_store

router = APIRouter()


@router.api_route("/health", methods=["GET", "HEAD"])
def health():
    """Tiny endpoint for uptime monitors. Does not touch the database."""
    return {"status": "ok"}


def _get_or_404(service_id):
    service = crud.get_service(service_id)
    if not service:
        raise HTTPException(status_code=404, detail="Service not found")
    return service


@router.post("/services", response_model=ServiceOut, status_code=201)
def create_service(body: ServiceCreate, background: BackgroundTasks):
    try:
        service_id = crud.add_service(body.host, body.port)
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="That host and port is already monitored")
    background.add_task(check_and_store, crud.get_service(service_id))  # first check runs in background
    return crud.get_service_with_status(service_id)


@router.get("/services", response_model=List[ServiceOut])
def list_services():
    return crud.list_services()


@router.get("/services/{service_id}", response_model=ServiceOut)
def get_service(service_id: int):
    _get_or_404(service_id)
    return crud.get_service_with_status(service_id)


@router.delete("/services/{service_id}")
def delete_service(service_id: int):
    if not crud.delete_service(service_id):
        raise HTTPException(status_code=404, detail="Service not found")
    return {"deleted": service_id}


@router.post("/services/{service_id}/check")
def check_now(service_id: int):
    service = _get_or_404(service_id)
    return check_and_store(service)


@router.get("/services/{service_id}/latest")
def latest(service_id: int):
    _get_or_404(service_id)
    result = crud.get_latest_result(service_id)
    if result is None:
        raise HTTPException(status_code=404, detail="No check has run yet")
    return result


@router.get("/services/{service_id}/history")
def history(service_id: int):
    _get_or_404(service_id)
    return crud.get_history(service_id)


@router.get("/alerts")
def alerts():
    return crud.list_alerts()


@router.post("/alerts/{alert_id}/dismiss")
def dismiss(alert_id: int):
    if not crud.dismiss_alert(alert_id):
        raise HTTPException(status_code=404, detail="Alert not found")
    return {"dismissed": alert_id}
