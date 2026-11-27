"""Step 5: turn raw findings into issues, a status and plain-English advice."""

EXPIRY_THRESHOLDS = (30, 14, 7)   # days

WEAK_CIPHER_WORDS = ("RC4", "3DES", "DES", "MD5", "NULL", "EXPORT", "ANON")
WEAK_SIGNATURES = ("md5", "sha1")

ADVICE = {
    "expired": "The certificate has expired. Renew it immediately.",
    "expiring_7": "Expires in 7 days or less. Renew it today.",
    "expiring_14": "Expires within 14 days. Schedule a renewal this week.",
    "expiring_30": "Expires within 30 days. Plan the renewal soon.",
    "self_signed": "Self-signed certificate. Browsers will not trust it. Use one from a trusted CA such as Let's Encrypt.",
    "hostname_mismatch": "The certificate does not cover this hostname. Reissue it with the correct domain in the SANs.",
    "untrusted_root": "The certificate chain ends at an untrusted root. Install the full chain from a trusted CA.",
    "weak_tls": "Server still accepts TLS 1.0 or 1.1. Disable them and allow only TLS 1.2 and 1.3.",
    "no_tls13": "TLS 1.3 is not supported. Enable it if your server software allows.",
    "weak_cipher": "A weak cipher was negotiated. Remove RC4, 3DES and other legacy ciphers from the server config.",
    "weak_key": "The RSA key is shorter than 2048 bits. Generate a new 2048 or 4096 bit key.",
    "weak_signature": "The certificate is signed with MD5 or SHA-1. Reissue it with SHA-256 or better.",
}

CRITICAL = {"expired", "expiring_7", "self_signed", "hostname_mismatch", "untrusted_root"}


def evaluate(raw):
    """raw = dict with keys: certificate, tls, verification (see docs/result_schema.json).

    Returns {"issues": [...], "status": ..., "recommendations": [...]}.
    """
    issues = []
    cert = raw.get("certificate") or {}
    tls = raw.get("tls") or {}
    ver = raw.get("verification") or {}

    # verification result (expired / self_signed / hostname_mismatch / untrusted_root)
    reason = ver.get("reason")
    if ver.get("valid") is False and reason in ADVICE:
        issues.append(reason)

    # days remaining
    days = cert.get("days_remaining")
    if days is not None and "expired" not in issues:
        if days < 0:
            issues.append("expired")
        elif days <= 7:
            issues.append("expiring_7")
        elif days <= 14:
            issues.append("expiring_14")
        elif days <= 30:
            issues.append("expiring_30")

    # TLS versions
    supported = tls.get("supported_versions") or {}
    if supported.get("TLSv1.0") or supported.get("TLSv1.1"):
        issues.append("weak_tls")
    if supported.get("TLSv1.3") is False:  # None means "could not test", so no issue
        issues.append("no_tls13")

    # cipher
    cipher = (tls.get("cipher") or "").upper()
    if any(w in cipher for w in WEAK_CIPHER_WORDS):
        issues.append("weak_cipher")

    # key and signature
    if cert.get("key_type") == "RSA" and (cert.get("key_size") or 4096) < 2048:
        issues.append("weak_key")
    sig = (cert.get("signature_algorithm") or "").lower()
    if any(w in sig for w in WEAK_SIGNATURES):
        issues.append("weak_signature")

    issues = list(dict.fromkeys(issues))  # remove duplicates, keep order
    if any(i in CRITICAL for i in issues):
        status = "critical"
    elif issues:
        status = "warning"
    else:
        status = "healthy"

    return {
        "issues": issues,
        "status": status,
        "recommendations": [ADVICE[i] for i in issues],
    }
