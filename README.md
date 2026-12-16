# RAGShield

> **This repository is archived.** Its code moved into [AgentShield](https://github.com/HoZafari/AgentShield) as [`agentshield.rag`](https://github.com/HoZafari/AgentShield/tree/main/src/agentshield/rag), where it shares one proof format and test suite with the other controls. Install with `pip install -e .` from AgentShield and import `agentshield.rag`. This copy is kept read-only for history.

[![CI](https://github.com/HoZafari/RAGShield/actions/workflows/ci.yml/badge.svg)](https://github.com/HoZafari/RAGShield/actions/workflows/ci.yml)

**Part of the [five-project agent security portfolio](https://github.com/HoZafari/AgentShield/blob/main/docs/PORTFOLIO.md).**

**Security controls for retrieval-augmented generation (RAG) systems.** RAGShield is a hands-on reference implementation focused on tenant isolation, document classification, untrusted-content inspection, prompt-injection quarantine, and retrieval-time policy enforcement.

> Status: research-grade reference implementation. The current release provides a deterministic retrieval security core and API; it is not a complete production DLP product or semantic prompt-injection classifier.

## Security capabilities

- Tenant isolation enforced before content is returned.
- Classification-aware access control (`public`, `internal`, `confidential`, `restricted`).
- Explicit role requirement for confidential and restricted material.
- Fail-closed handling of unknown classification labels.
- Explainable indicators for instruction override, secret-exfiltration requests, tool directives, email addresses, and common API credential formats.
- Quarantine of untrusted documents with high-risk findings, and critical findings regardless of trust.
- Bounded document and scanner input sizes.
- Regression tests for cross-tenant access, privilege boundaries, injection payloads, and API validation.

## Architecture

```mermaid
flowchart LR
    A[Authenticated principal] --> B[Retrieval adapter]
    B --> C[Tenant and classification policy]
    C -->|authorised candidates| D[Content risk scanner]
    D --> E{Critical or untrusted high risk?}
    E -->|yes| F[Quarantine / exclude]
    E -->|no| G[Labelled retrieval results]
    G --> H[LLM context assembly]
    F --> I[Security telemetry]
    G --> I
```

The host application remains responsible for authenticating principals and supplying candidates from its vector or search backend. RAGShield must be called before retrieved content is placed into model context.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
pytest
uvicorn ragshield.api:app --app-dir src --reload
```

API docs: `http://127.0.0.1:8000/docs`

## Authenticated retrieval example

Provision a high-entropy demo token and server-side catalog (local environment only):

```bash
export RAGSHIELD_PRINCIPALS_JSON='{"REPLACE_WITH_TOKEN_SHA256":{"subject":"analyst-7","tenant_id":"tenant-a","roles":[]}}'
export RAGSHIELD_DOCUMENTS_JSON='{"kb-101":{"tenant_id":"tenant-a","owner":"knowledge-team","text":"Office opening hours","classification":"internal"}}'
curl -X POST http://127.0.0.1:8000/v1/retrieval/evaluate \
  -H "Authorization: Bearer $DEMO_TOKEN" -H "Content-Type: application/json" \
  -d '{"candidates":[{"document_id":"kb-101"}]}'
```

Replace the placeholder with the SHA-256 hex digest of the token in DEMO_TOKEN. The API resolves identity and document metadata server-side. Findings never echo matched text. See [privacy boundary](docs/PRIVACY_BOUNDARY.md).

## Important limitations

- Regex-based indicators have false positives and false negatives. They do not understand semantic intent or guarantee prompt-injection prevention.
- The engine accepts trusted provenance only from its host integration. The HTTP API does not accept a client trust flag.
- The reference API authenticates a bearer token against server configuration. Production deployments require managed workload identity and credential rotation.
- No vector database or LLM provider is bundled. Retrieval is intentionally injected so the security layer can be integrated with pgvector, OpenSearch, Elasticsearch, FAISS, or another backend.
- Do not use this prototype as the sole security control for regulated or high-impact workloads.

## Repository map

- `src/ragshield/`: policy, scanner, engine, API and domain models.
- `tests/`: adversarial, policy and API regression tests.
- `docs/THREAT_MODEL.md`: assets, trust boundaries, threats and mitigations.

## Licence

Apache License 2.0. See `LICENSE`.


## Security hardening in 0.2.0

The retrieval API now requires a bearer credential resolved through the server-side RAGSHIELD_PRINCIPALS_JSON registry. The registry maps SHA-256 token digests to subject, tenant_id and roles claims. Caller-supplied identity and roles are rejected. API-supplied candidate documents are always treated as untrusted; the API does not accept a trusted provenance flag. Configure the registry through protected runtime configuration, use high-entropy credentials, rotate them, and integrate enterprise OIDC or mTLS for production. This remains a reference authentication adapter, not a full enterprise identity provider.


## Server-side document provenance

The public API accepts document identifiers only. Document content, tenant, owner and classification are resolved from the server-controlled RAGSHIELD_DOCUMENTS_JSON catalog; clients cannot forge those fields. The public API treats all documents as untrusted. Populate this catalog only from a controlled ingestion pipeline and protect it as sensitive configuration. Replace the JSON catalog with a trusted retrieval adapter when integrating a vector database. The principal registry remains server-side and must be provisioned through protected runtime configuration.

The JSON catalog is a development/reference mechanism. Never accept writes to this catalog from the public retrieval API.
