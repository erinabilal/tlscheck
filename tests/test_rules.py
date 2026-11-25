from checker.rules import evaluate


def raw(days=90, valid=True, reason="none", supported=None, cipher="TLS_AES_256_GCM_SHA384",
        key_type="RSA", key_size=2048, sig="sha256WithRSAEncryption"):
    return {
        "certificate": {"days_remaining": days, "key_type": key_type, "key_size": key_size,
                        "signature_algorithm": sig},
        "tls": {"cipher": cipher,
                "supported_versions": supported or {"TLSv1.0": False, "TLSv1.1": False,
                                                    "TLSv1.2": True, "TLSv1.3": True}},
        "verification": {"valid": valid, "reason": reason},
    }


def test_healthy():
    r = evaluate(raw())
    assert r["status"] == "healthy" and r["issues"] == []


def test_expired():
    r = evaluate(raw(days=-3, valid=False, reason="expired"))
    assert r["issues"] == ["expired"] and r["status"] == "critical"


def test_expiring_thresholds():
    assert "expiring_30" in evaluate(raw(days=25))["issues"]
    assert "expiring_14" in evaluate(raw(days=10))["issues"]
    assert "expiring_7" in evaluate(raw(days=5))["issues"]


def test_self_signed():
    assert "self_signed" in evaluate(raw(valid=False, reason="self_signed"))["issues"]


def test_weak_tls_and_cipher():
    r = evaluate(raw(supported={"TLSv1.0": True, "TLSv1.1": True, "TLSv1.2": True, "TLSv1.3": False},
                     cipher="ECDHE-RSA-RC4-SHA"))
    assert "weak_tls" in r["issues"] and "weak_cipher" in r["issues"]
    assert r["status"] == "warning"


def test_untestable_tls13_is_not_an_issue():
    r = evaluate(raw(supported={"TLSv1.0": False, "TLSv1.1": False, "TLSv1.2": True, "TLSv1.3": None}))
    assert r["issues"] == [] and r["status"] == "healthy"
