"""Step 1: connect with verification OFF and grab the certificate."""
import socket
import ssl


def fetch_cert(host, port=443, timeout=10):
    """Return {"der": bytes, "tls_version": str, "cipher": str, "cipher_bits": int}.

    Verification is off on purpose, so we can still read bad certificates
    (expired, self-signed, wrong host). verify.py does the strict check.
    Raises on network failure; service.py catches it.
    """
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    try:
        # allow old servers (TLS 1.0/1.1) so we can still inspect them
        ctx.minimum_version = ssl.TLSVersion.TLSv1
    except (ValueError, ssl.SSLError):
        pass
    try:
        ctx.set_ciphers("DEFAULT:@SECLEVEL=0")  # not supported on LibreSSL, ignore
    except ssl.SSLError:
        pass

    with socket.create_connection((host, port), timeout=timeout) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as ssock:
            name, _proto, bits = ssock.cipher()
            return {
                "der": ssock.getpeercert(binary_form=True),
                "tls_version": ssock.version(),
                "cipher": name,
                "cipher_bits": bits,
            }
