"""Decide whether a 30/14/7-day threshold was just crossed, then alert."""
import json
import os
import urllib.request

from backend import crud
from checker.rules import EXPIRY_THRESHOLDS


def _send_webhook(payload):
    url = os.environ.get("WEBHOOK_URL")
    if not url:
        return
    try:
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}
        )
        urllib.request.urlopen(req, timeout=5)
    except Exception:  # an alert failure must never break a check
        pass


def check_alerts(service, result, previous_days):
    """Create an in-dashboard alert (and webhook) if a threshold was just crossed.

    previous_days is days_remaining from the check before this one (None if first check).
    Returns the message, or None.
    """
    days = (result.get("certificate") or {}).get("days_remaining")
    if days is None:
        return None

    message = None
    if days < 0 and (previous_days is None or previous_days >= 0):
        message = f"{service['host']}: certificate has expired"
    elif days >= 0:
        crossed = [t for t in EXPIRY_THRESHOLDS
                   if days <= t and (previous_days is None or previous_days > t)]
        if crossed:
            message = f"{service['host']}: certificate expires in {days} days (crossed {min(crossed)}-day threshold)"

    if message:
        crud.add_alert(service["id"], message)
        _send_webhook({"text": message, "host": service["host"], "days_remaining": days})
    return message
