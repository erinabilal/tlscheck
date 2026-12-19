# TLSCheck

TLSCheck is a web-based TLS and certificate monitoring project that checks whether HTTPS services are reachable, valid, and configured securely. It inspects certificate expiry, certificate identity and trust, TLS protocol support, cipher suites, RSA key size, and certificate signatures, then turns the findings into health statuses and actionable recommendations.

This project was developed by Maidah Tariq and Erina Bilal for the semester 3 Computer Networks course project.

## Features

- **Certificate monitoring** — Track hostname and port combinations with automatic certificate checks.
- **Certificate details** — View issuer, subject, expiry date, remaining validity, key type, key size, signature algorithm, and subject alternative names.
- **Chain verification** — Check certificate validity, hostname matching, and trust of the certificate chain.
- **TLS protocol checks** — Test TLS 1.0, 1.1, 1.2, and 1.3 support independently.
- **Cipher analysis** — Record the negotiated cipher and identify legacy or weak cipher suites.
- **Health scoring** — Group findings into `healthy`, `warning`, `critical`, or `error` states.
- **Plain-English recommendations** — Display guidance for expired, self-signed, mismatched, weak, or otherwise misconfigured services.
- **Alert management** — Create alerts when certificate thresholds are crossed and dismiss them after review.
- **Check history** — Review previous scan results and a days-remaining chart for every monitored service.
- **Scheduled checks** — Automatically run checks for all services at a configurable interval.
- **Dashboard tools** — Add, search, sort, scan, and delete services from the web interface.
- **Scan All** — Run an immediate check for every monitored service.
- **Dark mode** — Switch the dashboard and detail pages between light and dark themes.
- **Responsive dashboard** — Manage services and view results from the included HTML, CSS, and JavaScript frontend.

## Screenshots

### Dashboard

![TLSCheck dashboard](docs/screenshots/01-dashboard.png)

### Service details

![TLSCheck service details](docs/screenshots/02-example-detail.png)

### Certificate history chart

![TLSCheck certificate history chart](docs/screenshots/03-example-tls-chart.png)

## How It Works

TLSCheck follows this workflow for every monitored service:

1. A service is added through the web interface or API. Hostnames such as `https://example.com/path` are normalized to `example.com`, and port 443 is used by default.
2. The checker opens a TLS connection with certificate verification turned off so it can still read expired, self-signed, or mismatched certificates. It records the leaf certificate, negotiated TLS version, and cipher.
3. Certificate parsing extracts subject, issuer, validity dates, remaining days, SANs, key type, key size, and signature algorithm.
4. The service is tested separately for support of TLS 1.0, 1.1, 1.2, and 1.3.
5. A second, verifying connection checks certificate validity, hostname matching, and whether the chain is trusted.
6. The rules engine converts those findings into issue codes, plain-English recommendations, and an overall status.
7. FastAPI stores the result in SQLite, exposes it through the API, updates the dashboard, and creates alerts when a 30-, 14-, or 7-day expiry threshold is crossed or a certificate expires.
8. The scheduler repeats this workflow for every saved service at the configured interval. A manual scan or Scan All can run the same check immediately.

## Technology Stack

- **Backend:** Python, FastAPI
- **TLS checks:** Python `ssl` and `socket` modules
- **Certificate parsing:** `cryptography`
- **Database:** SQLite
- **Scheduling:** APScheduler
- **Server:** Uvicorn
- **Frontend:** HTML, CSS, vanilla JavaScript, and Chart.js for the history chart
- **Testing:** pytest

## Project Structure

```text
tlscheck/
├── backend/
│   ├── __init__.py     # Marks backend as a Python package
│   ├── alerts.py       # Alert creation and dismissal logic
│   ├── crud.py         # SQLite create, read, update, and delete operations
│   ├── database.py     # Database initialization and connection handling
│   ├── main.py         # FastAPI application and static frontend mounting
│   ├── models.py       # Pydantic request and response models
│   ├── routes.py       # REST API endpoints
│   └── scheduler.py    # Periodic background checks
├── checker/
│   ├── __init__.py     # Marks checker as a Python package
│   ├── fetch.py        # Fetch certificate and connection details
│   ├── parse.py        # Parse certificate fields
│   ├── rules.py        # Health rules and recommendations
│   ├── service.py      # End-to-end service-check workflow
│   ├── tls_versions.py # TLS protocol support tests
│   └── verify.py       # Certificate verification tests
├── frontend/
│   ├── js/
│   │   ├── api.js      # Shared API calls and theme helpers
│   │   ├── dashboard.js
│   │   └── detail.js
│   ├── index.html      # Service dashboard
│   ├── service.html    # Service detail page
│   └── style.css       # Shared styles
├── tests/
│   ├── sample_results.json  # Fake scan results used by API tests
│   ├── test_api.py          # FastAPI endpoint tests
│   ├── test_checker.py      # Live checker tests against public hosts
│   └── test_rules.py        # Status and recommendation tests
├── docs/
│   ├── screenshots/         # Application screenshots
│   ├── openssl_crosscheck.txt
│   ├── pytest_output.txt
│   ├── result_schema.json
│   └── test_results.md
├── .gitignore
├── requirements.txt
└── README.md
```

## Requirements

- Python 3.10 or newer
- `pip`
- Git
- OpenSSL support available through your Python installation
- Internet access when checking live HTTPS services

## Run on Windows

Open PowerShell, then clone the repository and enter the project folder:

```powershell
git clone https://github.com/erinabilal/tlscheck.git
cd tlscheck
```

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once in the same window, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

Install dependencies and start the app from the repository root:

```powershell
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

To start the server without scheduled background checks:

```powershell
$env:DISABLE_SCHEDULER="1"
uvicorn backend.main:app --reload
```

## Run on macOS

Open Terminal, then clone the repository and enter the project folder:

```bash
git clone https://github.com/erinabilal/tlscheck.git
cd tlscheck
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies and start the app from the repository root:

```bash
pip install -r requirements.txt
uvicorn backend.main:app --reload
```

To start the server without scheduled background checks:

```bash
DISABLE_SCHEDULER=1 uvicorn backend.main:app --reload
```

## Open the App

After the server starts, open:

- **Web interface:** <http://localhost:8000>
- **Interactive API documentation:** <http://localhost:8000/docs>
- **Alternative API documentation:** <http://localhost:8000/redoc>
- **Health check:** <http://localhost:8000/health>

Stop the server with `Ctrl+C`.

## Configuration

| Variable | Default | Purpose |
|---|---:|---|
| `TLSCHECK_DB` | `tlscheck.db` | SQLite database file location |
| `CHECK_INTERVAL_HOURS` | `6` | Interval between scheduled scans |
| `DISABLE_SCHEDULER` | Not set | Set to `1` to prevent scheduled checks from starting |
| `WEBHOOK_URL` | Not set | Optional webhook URL for alerts |
| `SEED_HOSTS` | Not set | Comma-separated hosts to add on startup if the database is empty, for example `example.com,github.com,expired.badssl.com:443` |

Windows PowerShell example:

```powershell
$env:TLSCHECK_DB="tlscheck.db"
$env:CHECK_INTERVAL_HOURS="12"
uvicorn backend.main:app --reload
```

macOS example:

```bash
TLSCHECK_DB=/tmp/tlscheck.db CHECK_INTERVAL_HOURS=12 uvicorn backend.main:app --reload
```

## API Overview

| Method | Endpoint | Description |
|---|---|---|
| `GET`, `HEAD` | `/health` | Confirm that the API is running |
| `POST` | `/services` | Add a service for monitoring |
| `GET` | `/services` | List all monitored services |
| `GET` | `/services/{id}` | Get a service and its latest status |
| `DELETE` | `/services/{id}` | Remove a monitored service |
| `POST` | `/services/{id}/check` | Run a check immediately |
| `GET` | `/services/{id}/latest` | Get the latest scan result |
| `GET` | `/services/{id}/history` | Get previous scan results |
| `GET` | `/alerts` | List active alerts |
| `POST` | `/alerts/{id}/dismiss` | Dismiss an alert |

### Example: Add a Service

Windows PowerShell:

```powershell
curl.exe -X POST http://localhost:8000/services -H "Content-Type: application/json" -d "{\"host\":\"github.com\",\"port\":443}"
```

macOS:

```bash
curl -X POST http://localhost:8000/services \
  -H "Content-Type: application/json" \
  -d '{"host":"github.com","port":443}'
```

Hostnames may be supplied as plain hostnames or with a scheme and path. TLSCheck normalizes input such as `https://example.com/path` to `example.com` and uses port 443 by default.

## Health and Alert Rules

TLSCheck uses the following broad status model:

- `healthy` — No detected issue.
- `warning` — A non-critical issue is present.
- `critical` — Immediate attention is recommended.
- `error` — The service could not be checked.

Important findings include:

- Certificate expired
- Certificate expiring within 7, 14, or 30 days
- Self-signed certificate
- Hostname mismatch
- Untrusted certificate root
- TLS 1.0 or TLS 1.1 support
- TLS 1.3 not supported, when the protocol is testable
- Weak cipher suites
- RSA keys shorter than 2048 bits
- Legacy MD5 or SHA-1 signatures

## Testing

Activate the virtual environment, then run the complete test suite from the repository root.

Windows:

```powershell
pytest -v
```

macOS:

```bash
pytest -v
```

The tests cover:

- API service creation and validation
- Duplicate-service handling
- Manual checks and scan history
- Alert creation and dismissal
- Service deletion
- Unknown-service responses
- Health endpoint and optional host seeding
- Static frontend/API integration
- Certificate parsing and health-rule evaluation
- Live checks against public test hosts

`tests/test_api.py` and `tests/test_rules.py` use sample results, so they can run without internet access. `tests/test_checker.py` connects to public hosts such as `badssl.com`, so that file needs internet access.
