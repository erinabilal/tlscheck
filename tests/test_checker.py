"""Needs internet. One case per badssl.com host = our accuracy table."""
import pytest

from checker.service import check_service

CASES = [
    ("expired.badssl.com", 443, "expired"),
    ("self-signed.badssl.com", 443, "self_signed"),
    ("wrong.host.badssl.com", 443, "hostname_mismatch"),
    ("untrusted-root.badssl.com", 443, "untrusted_root"),
    ("tls-v1-0.badssl.com", 1010, "weak_tls"),
    ("tls-v1-1.badssl.com", 1011, "weak_tls"),
    ("rc4.badssl.com", 443, "weak_cipher"),
]


@pytest.mark.parametrize("host,port,code", CASES)
def test_badssl(host, port, code):
    r = check_service(host, port)
    assert r["reachable"], r["error"]
    assert code in r["issues"], r["issues"]


def test_healthy():
    r = check_service("badssl.com")
    assert r["reachable"] and "expired" not in r["issues"]


def test_unreachable_never_raises():
    r = check_service("this-host-does-not-exist.invalid")
    assert r["reachable"] is False and r["status"] == "error"
