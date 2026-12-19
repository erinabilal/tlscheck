# Test results

Run on Windows with Python 3.11.8 (OpenSSL 3.0.13). Full output: docs/pytest_output.txt
Overall: 26 tests, 22 passed, 4 failed.

## Accuracy table (checker vs badssl.com)

| Host | Expected issue | Result |
|------|----------------|--------|
| expired.badssl.com | expired | FAIL (see note) |
| self-signed.badssl.com | self_signed | FAIL (see note) |
| wrong.host.badssl.com | hostname_mismatch | PASS |
| untrusted-root.badssl.com | untrusted_root | PASS |
| tls-v1-0.badssl.com:1010 | weak_tls | PASS |
| tls-v1-1.badssl.com:1011 | weak_tls | PASS |
| rc4.badssl.com | weak_cipher | FAIL (see note) |
| badssl.com (healthy check) | no expired issue | FAIL (see note) |
| unreachable host | never raises, status error | PASS |

Checker accuracy on the badssl hosts in this run: 4 of 7 issue codes detected.

Note on the expired, self-signed, and badssl.com failures: the first certificate
fetch timed out. `check_service` handled that as designed (`reachable` false,
`status` error, no crash). A later manual probe from the same machine reached
those hosts and reported the expected certificate results.

Note on the rc4 failure: the connection failed with SSLV3_ALERT_HANDSHAKE_FAILURE.
This Windows Python uses OpenSSL 3.0.13, which does not complete the RC4 handshake,
so the checker never saw the weak cipher. `check_service` handled it as designed
(`reachable` false, `status` error, no crash). The weak_cipher rule itself is
covered by test_rules.py.

## Other test groups

- tests/test_rules.py: 6 of 6 passed (healthy, expired, 30/14/7 day thresholds,
  self-signed, weak TLS and cipher, untestable TLS 1.3 not flagged).
- tests/test_api.py: 11 of 11 passed (add, list, host cleaning, duplicate, bad input,
  check now, history, alerts, delete, unknown id, frontend served, health endpoint,
  optional SEED_HOSTS).
- tests/test_checker.py: 5 of 9 passed.

## Cross-check with openssl

An earlier run tested example.com with `openssl s_client` (OpenSSL 3.6.4). It
confirmed that the server accepts TLS 1.0, TLS 1.1 and TLS 1.2. See
docs/openssl_crosscheck.txt. Cloudflare's default minimum TLS version is 1.0, which
explains the weak_tls warning. That earlier checker run showed TLS 1.3 as
"not tested" because it used LibreSSL, which has no TLS 1.3 support. The Windows
Python used for this pytest run does support TLS 1.3.

## Screenshots

docs/screenshots/ holds the current dashboard and the detail pages for
example.com, expired.badssl.com, self-signed.badssl.com, wrong.host.badssl.com
and github.com. Each detail capture is followed by that service's certificate
history chart.

These screenshots were taken on the same Windows machine as the pytest run.
On that machine, github.com and example.com were reported as `untrusted_root`
because certificate verification returned "unable to get issuer certificate".
The badssl detail pages show the expected expired, self-signed, and hostname
mismatch findings.
