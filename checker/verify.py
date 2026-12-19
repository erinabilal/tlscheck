"""Step 3: a second, normal (verifying) connection to learn WHY a cert is bad."""
import socket
import ssl

# OpenSSL verify codes -> our reason strings
_CODES = {
    10: "expired",            # certificate has expired
    18: "self_signed",        # self-signed certificate (leaf)
    19: "untrusted_root",     # self-signed certificate in chain
    20: "untrusted_root",     # unable to get local issuer certificate
    21: "untrusted_root",     # unable to verify the first certificate
    62: "hostname_mismatch",  # hostname mismatch
}


def _verify_once(host, port, timeout):
    """Run one verifying handshake and map the result to our reason strings."""
    ctx = ssl.create_default_context()
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=host):
                return {"valid": True, "reason": "none"}
    except ssl.SSLCertVerificationError as e:
        reason = _CODES.get(e.verify_code)
        if reason is None:
            msg = (e.verify_message or "").lower()
            if "expired" in msg:
                reason = "expired"
            elif "hostname" in msg or "doesn't match" in msg:
                reason = "hostname_mismatch"
            elif "self" in msg:
                reason = "self_signed"
            else:
                reason = "untrusted_root"
        return {"valid": False, "reason": reason}
    except (ssl.SSLError, OSError):
        return {"valid": False, "reason": "error"}


def verify_cert(host, port=443, timeout=10):
    """Return {"valid": bool, "reason": expired|self_signed|hostname_mismatch|untrusted_root|none|error}.

    A timeout or other connection failure is retried once, so a single slow
    handshake does not drop a real certificate problem.
    """
    result = _verify_once(host, port, timeout)
    if result["reason"] == "error":
        result = _verify_once(host, port, timeout)
    return result
