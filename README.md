# TLSCheck

TLSCheck is a web-based TLS and certificate monitoring project that checks whether HTTPS services are reachable, valid, and configured securely. It inspects certificate expiry, certificate identity and trust, TLS protocol support, cipher suites, RSA key size, and certificate signatures, then turns the findings into health statuses and actionable recommendations.

This project was developed by Maidah Tariq and Erina Bilal for the semester 3 Computer Networks course project.

## Features

- **Certificate monitoring** — Track hostname and port combinations with automatic certificate checks.
- **Certificate details** — View issuer, subject, expiry date, remaining validity, key type, key size, and signature algorithm.
- **Chain verification** — Check certificate validity, hostname matching, and trust of the certificate chain.
- **TLS protocol checks** — Test TLS 1.0, 1.1, 1.2, and 1.3 support independently.
- **Cipher analysis** — Record the negotiated cipher and identify legacy or weak cipher suites.
- **Health scoring** — Group findings into `healthy`, `warning`, `critical`, or `error` states.
- **Plain-English recommendations** — Display guidance for expired, self-signed, mismatched, weak, or otherwise misconfigured services.
- **Alert management** — Create alerts when certificate thresholds are crossed and dismiss them after review.
- **Check history** — Review previous scan results for every monitored service.
- **Scheduled checks** — Automatically run checks for all services at a configurable interval.
- **Responsive dashboard** — Manage services and view results from the included HTML, CSS, and JavaScript frontend.

## Screenshots

### Dashboard

![TLSCheck dashboard](docs/screenshots/01-dashboard.png)

### Service details

![TLSCheck service details](docs/screenshots/02-example-detail.png)

### Example TLS protocol chart

![TLS protocol support chart](docs/screenshots/03-example-tls-chart.png)

## How It Works

1. A service is added through the web interface or API.
2. The checker fetches the service certificate and negotiated TLS connection details.
3. Certificate parsing extracts subject, issuer, expiry, key, and signature information.
4. The service is tested separately for support of TLS 1.0, 1.1, 1.2, and 1.3.
5. Certificate-chain verification checks validity, hostname matching, trust, and platform support.
6. The rules engine converts the findings into issues, recommendations, and an overall status.
7. FastAPI stores the result in SQLite, exposes it through the API, and creates alerts for important conditions.

## Technology Stack

- **Backend:** Python, FastAPI
- **TLS checks:** Python `ssl` and `socket` modules, OpenSSL-backed certificate handling
- **Database:** SQLite
- **Scheduling:** APScheduler
- **Server:** Uvicorn
- **Frontend:** HTML, CSS, vanilla JavaScript
- **Testing:** pytest

## Project Structure

```text
tlscheck/
├── backend/
│   ├── alerts.py       # Alert creation and dismissal logic
│   ├── crud.py         # SQLite create, read, update, and delete operations
│   ├── database.py     # Database initialization and connection handling
│   ├── main.py         # FastAPI application and static frontend mounting
│   ├── models.py       # Pydantic request and response models
│   ├── routes.py       # REST API endpoints
│   └── scheduler.py    # Periodic background checks
├── checker/
│   ├── fetch.py        # Fetch certificate and connection details
│   ├── parse.py        # Parse certificate fields
│   ├── rules.py        # Health rules and recommendations
│   ├── service.py      # End-to-end service-check workflow
│   ├── tls_versions.py # TLS protocol support tests
│   └── verify.py       # Certificate verification tests
├── frontend/
│   ├── js/             # Dashboard, detail, and API JavaScript
│   ├── index.html      # Service dashboard
│   ├── service.html    # Service detail page
│   └── style.css       # Shared styles
├── tests/
│   ├── test_api.py     # FastAPI endpoint tests
│   ├── test_checker.py # Certificate parsing/checker tests
│   └── test_rules.py   # Status and recommendation tests
├── docs/
│   ├── screenshots/    # Application screenshots
│   ├── result_schema.json
│   ├── test_results.md
│   └── pytest_output.txt
├── requirements.txt
└── README.md
```

## Installation

### Requirements

- Python 3.10 or newer
- `pip`
- OpenSSL support available through your Python installation

### Clone and set up

```bash
git clone https://github.com/erinabilal/tlscheck.git
cd tlscheck

python -m venv .venv
source .venv/bin/activate
```

On Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Project

Start the FastAPI application from the repository root:

```bash
uvicorn backend.main:app --reload
```

Open:

- **Web interface:** <http://localhost:8000>
- **Interactive API documentation:** <http://localhost:8000/docs>
- **Alternative API documentation:** <http://localhost:8000/redoc>

To disable the background scheduler when starting the server:

```bash
DISABLE_SCHEDULER=1 uvicorn backend.main:app --reload
```

On Windows PowerShell:

```powershell
$env:DISABLE_SCHEDULER="1"
uvicorn backend.main:app --reload
```

## Configuration

| Variable | Default | Purpose |
|---|---:|---|
| `TLSCHECK_DB` | `tlscheck.db` | SQLite database file location |
| `CHECK_INTERVAL_HOURS` | `6` | Interval between scheduled scans |
| `DISABLE_SCHEDULER` | Not set | Set to `1` to prevent scheduled checks from starting |
| `WEBHOOK_URL` | Not set | Optional webhook URL for alerts |

Example:

```bash
TLSCHECK_DB=/tmp/tlscheck.db CHECK_INTERVAL_HOURS=12 uvicorn backend.main:app --reload
```

## API Overview

| Method | Endpoint | Description |
|---|---|---|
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

Run the complete test suite from the repository root:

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
- Static frontend/API integration
- Certificate parsing and health-rule evaluation

Tests use mock or sample certificate results where possible, so internet access is not required for routine test runs.

## Development Documentation

- [Code layout and Git workflow](TLSCHECK%20Code%20Layout%20and%20Git%20Workflow.pdf)
- [Result JSON schema](docs/result_schema.json)
- [Test summary](docs/test_results.md)
- [OpenSSL cross-check notes](docs/openssl_crosscheck.txt)
- [Pytest output](docs/pytest_output.txt)

## Security and Scope

TLSCheck is a monitoring and educational project. A failed check means that the TLS endpoint could not be reached or evaluated under the project’s rules; it does not imply that a service is completely insecure. Certificate behavior can differ by client, operating system, OpenSSL build, network interception, and DNS configuration.

The project should not be the sole source of security decisions for production systems.

## Team

Developed by **Erina Bilal** for a Semester 3 Computer Networks course project.
