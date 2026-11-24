import pytest
from checker.service import check_service

CASES = [
    ("expired.badssl.com", 443, "expired"),
    ("self-signed.badssl.com", 443, "self_signed"),
    ("wrong.host.badssl.com", 443, "hostname_mismatch"),
    ("untrusted-root.badssl.com", 443, "untrusted_root"),
    ("tls-v1-2.badssl.com", 1012, "no_tls13"),
]

@pytest.mark.parametrize("host,port,code", CASES)
def test_badssl(host, port, code):
    r = check_service(host, port)
    assert r["reachable"], r["error"]
    assert code in r["issues"], r["issues"]

def test_healthy():
    r = check_service("sha256.badssl.com", 443)
    assert r["reachable"] is True
    assert r["status"] in ("healthy", "warning")
    assert r["issues"] in ([], ["no_tls13"])

def test_unreachable_never_raises():
    r = check_service("this-host-does-not-exist.invalid")
    assert r["reachable"] is False and r["status"] == "error"
