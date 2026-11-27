"""Step 2: turn DER bytes into readable certificate fields."""
from datetime import datetime, timezone

from cryptography import x509
from cryptography.hazmat.primitives.asymmetric import dsa, ec, rsa
from cryptography.x509.oid import NameOID


def _name(name):
    cn = name.get_attributes_for_oid(NameOID.COMMON_NAME)
    return cn[0].value if cn else name.rfc4514_string()


def _utc(cert, attr):
    try:                                   # cryptography >= 42
        return getattr(cert, attr + "_utc")
    except AttributeError:                 # older versions
        return getattr(cert, attr).replace(tzinfo=timezone.utc)


def parse_cert(der_bytes):
    cert = x509.load_der_x509_certificate(der_bytes)
    not_before = _utc(cert, "not_valid_before")
    not_after = _utc(cert, "not_valid_after")
    days_remaining = (not_after - datetime.now(timezone.utc)).days

    try:
        ext = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName)
        sans = ext.value.get_values_for_type(x509.DNSName)
    except x509.ExtensionNotFound:
        sans = []

    pub = cert.public_key()
    if isinstance(pub, rsa.RSAPublicKey):
        key_type = "RSA"
    elif isinstance(pub, ec.EllipticCurvePublicKey):
        key_type = "EC"
    elif isinstance(pub, dsa.DSAPublicKey):
        key_type = "DSA"
    else:
        key_type = type(pub).__name__
    key_size = getattr(pub, "key_size", None)

    return {
        "subject": _name(cert.subject),
        "issuer": _name(cert.issuer),
        "not_before": not_before.isoformat(),
        "not_after": not_after.isoformat(),
        "days_remaining": days_remaining,
        "sans": sans,
        "key_type": key_type,
        "key_size": key_size,
        "signature_algorithm": cert.signature_algorithm_oid._name
        or cert.signature_algorithm_oid.dotted_string,
    }
