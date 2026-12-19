"""Step 4: which TLS versions does the server accept? Tries each one alone."""
import socket
import ssl
import warnings

_VERSIONS = {
    "TLSv1.0": ssl.TLSVersion.TLSv1,
    "TLSv1.1": ssl.TLSVersion.TLSv1_1,
    "TLSv1.2": ssl.TLSVersion.TLSv1_2,
    "TLSv1.3": ssl.TLSVersion.TLSv1_3,
}
# what ssl.version() reports for each one
_REPORTED = {"TLSv1.0": "TLSv1", "TLSv1.1": "TLSv1.1", "TLSv1.2": "TLSv1.2", "TLSv1.3": "TLSv1.3"}


def _try(host, port, name, timeout):
    """True if the server accepted exactly this version, False if not,
    None if this Python/OpenSSL cannot test it (e.g. macOS LibreSSL has no TLS 1.3)."""
    version = _VERSIONS[name]
    if name == "TLSv1.3" and not ssl.HAS_TLSv1_3:
        return None
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            ctx.minimum_version = version
            ctx.maximum_version = version
    except (ValueError, ssl.SSLError):
        return None  # this Python/OpenSSL cannot even offer that version
    try:
        ctx.set_ciphers("DEFAULT:@SECLEVEL=0")  # not supported on LibreSSL, ignore
    except ssl.SSLError:
        pass
    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                # Some OpenSSL builds ignore min/max, so confirm what was really negotiated
                return ssock.version() == _REPORTED[name]
    except TimeoutError:
        return None  # slow handshake: do not treat this as "version rejected"
    except (ssl.SSLError, OSError):
        return False


def check_tls_versions(host, port=443, timeout=10):
    """Return e.g. {"TLSv1.0": False, "TLSv1.1": False, "TLSv1.2": True, "TLSv1.3": True}.
    A value of None means "could not be tested on this machine"."""
    return {name: _try(host, port, name, timeout) for name in _VERSIONS}
