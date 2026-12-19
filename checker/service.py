"""Step 6: the ONLY function Person B calls. Never raises."""
from datetime import datetime, timezone

from checker.fetch import fetch_cert
from checker.parse import parse_cert
from checker.rules import evaluate
from checker.tls_versions import check_tls_versions
from checker.verify import verify_cert


def check_service(host, port=443):
    result = {
        "host": host,
        "port": port,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "reachable": False,
        "status": "error",
        "issues": [],
        "recommendations": [],
        "certificate": None,
        "tls": None,
        "verification": None,
        "error": None,
    }
    try:
        fetched = fetch_cert(host, port)
        result["certificate"] = parse_cert(fetched["der"])
        result["verification"] = verify_cert(host, port)
        result["tls"] = {
            "negotiated_version": fetched["tls_version"],
            "cipher": fetched["cipher"],
            "cipher_bits": fetched["cipher_bits"],
            "supported_versions": check_tls_versions(host, port),
        }
        result["reachable"] = True
        result.update(evaluate(result))
        if (result["verification"] or {}).get("reason") == "error":
            # Certificate details were read, but trust/hostname could not be confirmed.
            result["status"] = "error"
            result["error"] = "Certificate verification could not be completed"
    except Exception as e:  # noqa: BLE001  (contract: never raise)
        result["reachable"] = False
        result["status"] = "error"
        result["error"] = f"{type(e).__name__}: {e}"
    return result
