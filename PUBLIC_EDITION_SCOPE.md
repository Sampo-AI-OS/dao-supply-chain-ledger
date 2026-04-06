# Public Edition Scope

This folder contains the curated public-edition version of the Supply Chain Audit Ledger node that sits around DAO Hub inside the Sampo AI OS ecosystem.

This node is published separately because it gives DAO Hub a concrete operational subsystem: auditable products, transfer events, and optional blockchain anchoring for provenance records.

## Included

This public edition intentionally includes:

- a working FastAPI backend for product tracking and audit events
- optional blockchain anchoring with a safe simulation fallback
- Docker runtime files and local development setup
- a small automated test suite for the public API surface
- documentation that explains the node's role relative to DAO Hub

## Intentionally Excluded

This repository does not include:

- the stale alternate app branch from the original source snapshot
- unfinished frontend assets that are not required for the public runtime
- private downstream ecosystem orchestration or internal business logic
- unpublished commercial, planning, or sales artifacts
- any broader private implementation that would expose disproportionate product moat

## Narrative Role

In public ecosystem terms:

- DAO Hub remains the orchestration center
- this repository is one operational ledger node around that center
- both were developed within Sampo AI OS

## Safety And Operational Notes

The default public runtime uses SQLite and simulated blockchain hashing so the project stays easy to review locally.

Live blockchain mode is opt-in through environment variables and is not required to evaluate the public edition.
