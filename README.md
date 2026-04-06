# DAO Supply Chain Ledger

DAO Supply Chain Ledger is a curated public-edition node from the Sampo AI OS ecosystem. It provides the operational provenance layer behind DAO Hub's supply-chain surfaces: tracked products, auditable transfer events, hash-based integrity records, and optional Ethereum anchoring.

This repository should be read as a standalone node around DAO Hub, not as the hub itself. DAO Hub remains the orchestration center. This node provides one concrete operational subsystem that the hub can point to for provenance, ledger events, and audit visibility.

See `PUBLIC_EDITION_SCOPE.md` for what is included here and what was intentionally left out.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-service-009688)
![Docker](https://img.shields.io/badge/Docker-ready-blue)

## What This Node Does

The public edition exposes three core capability groups:

1. Product registry
   Create and list supply-chain-tracked products with basic provenance metadata.

2. Event ledger
   Record transfers, inspections, and certifications as auditable events linked to products.

3. Integrity anchoring
   Hash each event and either simulate anchoring locally or push to an Ethereum-compatible provider when configured.

## Capability Summary

- authenticated product creation and event recording
- read access to products and their audit trails
- simulated blockchain mode for easy local review
- optional live blockchain mode through environment variables
- lightweight DAO Hub telemetry hook for node metrics
- Docker and local dev workflow suitable for portfolio evaluation

## Architecture Overview

The public edition is intentionally compact.

- `main.py` contains the API and route wiring
- `database.py`, `models.py`, `schemas.py`, `crud.py`, `auth.py`, and `blockchain.py` hold the node logic
- `tests/test_api.py` validates the public API surface against a local SQLite database

## Quick Start

### Docker

This is the fastest way to run the node.

```bash
docker compose up --build
```

By default, the service is published on `http://localhost:18003`.

Swagger UI:

```text
http://localhost:18003/docs
```

Health check:

```text
http://localhost:18003/health
```

Stop the stack:

```bash
docker compose down
```

### Local Development

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the API:

```bash
uvicorn main:app --reload --port 18003
```

Run tests:

```bash
pytest -q
```

## Configuration

The service is configured through environment variables.

- `APP_PORT`
- `DATABASE_URL`
- `SECRET_KEY`
- `ADMIN_PASSWORD`
- `DAO_HUB_URL`
- `DAO_NODE_ID`
- `ETH_PROVIDER_URI`
- `BLOCKCHAIN_CONTRACT_ADDRESS`
- `BLOCKCHAIN_PRIVATE_KEY`

The shipped defaults are for local demo use only. The default runtime uses SQLite and simulated hashing. Set the blockchain variables only if you want to test live anchoring.

## Authentication

The API uses Bearer tokens.

1. Request a token from `POST /api/v1/auth/token`
2. Use the returned access token for protected write endpoints

Default local development credentials:

- username: `admin`
- password: `change-me`

Example using `application/x-www-form-urlencoded`:

```text
username=admin&password=change-me
```

## Main Endpoints

Public endpoints:

- `GET /api/v1/products`
- `GET /api/v1/products/{product_id}`
- `GET /api/v1/events/{event_id}`
- `GET /api/v1/blockchain/status`
- `GET /health`

Protected endpoints:

- `POST /api/v1/products`
- `POST /api/v1/events`

## Example Event Payload

```json
{
  "product_id": "product-id-here",
  "from_party": "Farm Cooperative A",
  "to_party": "Regional Processor B",
  "event_type": "transfer",
  "location": "Oulu",
  "description": "Batch transferred with chain-of-custody verification."
}
```

## Relationship To DAO Hub

This repository is one Wave 1 satellite around DAO Hub.

Public narrative:

- DAO Hub is the ecosystem center
- DAO Supply Chain Ledger is a specialized provenance and audit node
- both were developed within Sampo AI OS

That structure lets the hub remain the flagship while this repo shows a concrete operational subsystem behind its supply-chain outputs.
