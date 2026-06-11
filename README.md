# Boomi API Gateway — Post-Installation Verification (PIV) Test Suite

Comprehensive automated test suite for verifying a Boomi API Gateway installation. All tests run against **mocked API responses** — no live Boomi connection required.

## Test Coverage

| # | Category | Tests | What It Verifies |
|---|----------|-------|------------------|
| 1 | Platform Prerequisites | 10 | OS/port/URL validation, gateway reachability |
| 2 | Gateway Installation | 4 | Atom ONLINE, type=MOLECULE, install token |
| 3 | Gateway Configuration | 4 | Atom properties, runtime properties, endpoint validation |
| 4–5 | Node Add/Remove | 8 | Cluster join, hostname, count, DELETE, remaining nodes ONLINE |
| 6 | Gateway Verification | 6 | ONLINE check, API components deployed, health validation |
| 7 | Environment Migration | 5 | Migration token, migrate, verify, error handling |
| 8 | Environment Update | 5 | Update config, verify, token, error handling |
| 9 | RBAC Provisioning | 5 | Create role, query roles, permissions mapping |
| 10 | RBAC User Addition | 4 | Assign user-role, verify, endpoint check |
| 11 | RBAC User Deletion | 5 | Query, delete, verify removal, error handling |
| 12 | API Deployment | 7 | Deploy package, policy attach, token, validation |
| 13 | API Undeployment | 4 | Undeploy, verify removal, error handling |
| 14 | API Verification | 3 | Active APIs, component status, deployment IDs |
| 15 | Application Creation | 7 | Create app, API key, validation, error handling |
| 16 | Application Deletion | 5 | Delete app, subscriptions check, verify removal |
| 17 | Plan Creation | 7 | Create plan, token, validation, error handling |
| 18 | Plan Update | 4 | Update rate limit, query, endpoint check |
| 19 | Plan Deletion | 5 | Delete plan, dependencies check, verify |
| 20 | Policy Rule Creation | 13 | Rate limit, IP filter, auth, CORS, quota rules + type validation |
| 21 | Policy Rule Update | 4 | Update rule, query, endpoint check |
| 22 | Policy Rule Deletion | 5 | Delete rule, detach check, verify |
| 23 | Gateway Node Stop | 2 | OFFLINE status, zero connections |
| 24 | Gateway Node Start | 3 | ONLINE status, version, config preserved |
| 25 | Gateway Health Monitoring | 4 | All nodes ONLINE, APIs active, health version |
|  | Status Parsing | 9 | ONLINE/OFFLINE/PAUSED/STOPPED/DELETED/UNKNOWN |
|  | SSL/TLS | 3 | HTTPS enforcement, SSL error handling |
|  | CORS | 2 | CORS rule creation, preflight methods |
|  | Quota | 2 | Quota rule creation, plan quota limits |
|  | Rate Limiting | 2 | Rate limit intervals, 429 handling |
|  | Error Handling | 6 | 404/500/503, ConnectionError, Timeout, retry |
|  | Validators | 21 | UUID, URL, timestamp, classification, status, deployment |

## Quick Start

```bash
pip install -e ".[test]"
pytest
```

### Run with coverage

```bash
pytest --cov=boomi_gw_piv --cov-report=term-missing
```

## Configuration

Tests use mock data by default. For live testing, set environment variables:

```bash
export BOOMI_GW_ATOM_URL="https://your-gateway:9090"
export BOOMI_GW_ATOM_ID="your-atom-uuid"
export BOOMI_GATEWAY_URL="https://your-gateway:9093"
export BOOMI_API_BASE_URL="https://api.boomi.com/api/rest/v1"
export BOOMI_ACCOUNT_ID="BOOMI_ACCOUNT-XXXXXX"
export BOOMI_USERNAME="user@example.com"
export BOOMI_API_TOKEN="your-api-token"
```

## Requirements

- Python 3.10+
- pytest, pytest-cov, pytest-mock, requests
