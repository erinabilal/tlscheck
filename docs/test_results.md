# Test results

Run on macOS with Python 3.9.6 (LibreSSL). Full output: docs/pytest_output.txt
Overall: 24 tests, 23 passed, 1 failed.

## Accuracy table (checker vs badssl.com)

| Host | Expected issue | Result |
|------|----------------|--------|
| expired.badssl.com | expired | PASS |
| self-signed.badssl.com | self_signed | PASS |
| wrong.host.badssl.com | hostname_mismatch | PASS |
| untrusted-root.badssl.com | untrusted_root | PASS |
| tls-v1-0.badssl.com:1010 | weak_tls | PASS |
| tls-v1-1.badssl.com:1011 | weak_tls | PASS |
| rc4.badssl.com | weak_cipher | FAIL (see note) |
| badssl.com (healthy check) | no expired issue | PASS |
| unreachable host | never raises, status error | PASS |

Checker accuracy on the badssl hosts: 6 of 7 issue codes detected.

Note on the rc4 failure: the connection failed with SSLV3_ALERT_HANDSHAKE_FAILURE. The
Python on this machine uses LibreSSL, which most likely does not offer the RC4 cipher, so
the handshake did not complete. check_service handled it as designed (reachable false,
status error, no crash). The weak_cipher rule itself is covered by test_rules.py.

## Other test groups

- tests/test_rules.py: 6 of 6 passed (healthy, expired, 30/14/7 day thresholds,
  self-signed, weak TLS and cipher, untestable TLS 1.3 not flagged).
- tests/test_api.py: 9 of 9 passed (add, list, duplicate, bad input, check now, history,
  alerts, delete, unknown id, frontend served).

## Cross-check with openssl

example.com was also tested with `openssl s_client` (OpenSSL 3.6.4). It confirmed that the
server accepts TLS 1.0, TLS 1.1 and TLS 1.2, matching the checker output. See
docs/openssl_crosscheck.txt. Cloudflare's default minimum TLS version is 1.0, which
explains the weak_tls warning. TLS 1.3 shows as "not tested" because LibreSSL has no
TLS 1.3 support.

## Screenshots

docs/screenshots/ holds the dashboard (one healthy, one warning, three critical hosts) and
the detail pages for example.com, expired.badssl.com, self-signed.badssl.com,
wrong.host.badssl.com and github.com.
