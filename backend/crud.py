"""All database functions."""
import json
import sqlite3

from backend.database import get_conn


def add_service(host, port=443):
    """Returns the new id. Raises sqlite3.IntegrityError if it already exists."""
    conn = get_conn()
    try:
        cur = conn.execute("INSERT INTO services (host, port) VALUES (?, ?)", (host, port))
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_service(service_id):
    conn = get_conn()
    row = conn.execute("SELECT * FROM services WHERE id = ?", (service_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def _with_status(conn, where="", args=()):
    rows = conn.execute(
        f"""
        SELECT s.id, s.host, s.port, s.created_at,
               r.status, r.days_remaining, r.checked_at AS last_checked, r.result_json
        FROM services s
        LEFT JOIN check_results r
          ON r.id = (SELECT MAX(id) FROM check_results WHERE service_id = s.id)
        {where}
        ORDER BY s.id
        """,
        args,
    ).fetchall()
    out = []
    for row in rows:
        d = dict(row)
        raw = d.pop("result_json")
        d["issues"] = json.loads(raw).get("issues", []) if raw else []
        d["status"] = d["status"] or "pending"
        out.append(d)
    return out


def list_services():
    conn = get_conn()
    try:
        return _with_status(conn)
    finally:
        conn.close()


def get_service_with_status(service_id):
    conn = get_conn()
    try:
        rows = _with_status(conn, "WHERE s.id = ?", (service_id,))
        return rows[0] if rows else None
    finally:
        conn.close()


def delete_service(service_id):
    """Returns True if something was deleted."""
    conn = get_conn()
    cur = conn.execute("DELETE FROM services WHERE id = ?", (service_id,))
    conn.commit()
    conn.close()
    return cur.rowcount > 0


def save_result(service_id, result):
    days = (result.get("certificate") or {}).get("days_remaining")
    conn = get_conn()
    conn.execute(
        "INSERT INTO check_results (service_id, checked_at, status, days_remaining, result_json) "
        "VALUES (?, ?, ?, ?, ?)",
        (service_id, result.get("checked_at", ""), result.get("status", "error"), days, json.dumps(result)),
    )
    conn.commit()
    conn.close()


def get_latest_result(service_id):
    conn = get_conn()
    row = conn.execute(
        "SELECT result_json FROM check_results WHERE service_id = ? ORDER BY id DESC LIMIT 1",
        (service_id,),
    ).fetchone()
    conn.close()
    return json.loads(row["result_json"]) if row else None


def get_history(service_id, limit=100):
    """Oldest to newest, last `limit` checks."""
    conn = get_conn()
    rows = conn.execute(
        "SELECT checked_at, status, days_remaining FROM ("
        "  SELECT * FROM check_results WHERE service_id = ? ORDER BY id DESC LIMIT ?"
        ") ORDER BY id",
        (service_id, limit),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def add_alert(service_id, message):
    conn = get_conn()
    conn.execute("INSERT INTO alerts (service_id, message) VALUES (?, ?)", (service_id, message))
    conn.commit()
    conn.close()


def list_alerts():
    conn = get_conn()
    rows = conn.execute(
        "SELECT a.id, a.service_id, s.host, a.message, a.created_at "
        "FROM alerts a JOIN services s ON s.id = a.service_id "
        "WHERE a.dismissed = 0 ORDER BY a.id DESC"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def dismiss_alert(alert_id):
    conn = get_conn()
    cur = conn.execute("UPDATE alerts SET dismissed = 1 WHERE id = ?", (alert_id,))
    conn.commit()
    conn.close()
    return cur.rowcount > 0
