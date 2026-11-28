# Architecture

## Component responsibilities

- **Host identity adapter:** authenticates the human or workload principal. The demo request schema is only a local integration harness and is not a production identity source.
- **Retrieval adapter:** obtains candidate records from the selected vector/search backend. Retrieval adapters must preserve tenant and document metadata.
- **RetrievalPolicy:** applies tenant isolation and classification/role constraints before document text is released.
- **ContentRiskScanner:** emits bounded, explainable indicators for suspicious instructions and selected sensitive-data patterns.
- **RAGSecurityEngine:** combines authorization and content findings, quarantines untrusted high-risk documents, and returns labelled safe results.
- **Context assembler:** belongs to the host application and may only consume returned results; it must not bypass RAGShield and directly use raw candidates.

## Ordering invariant

`authenticate principal -> retrieve candidate metadata -> authorize -> inspect content -> quarantine or release -> assemble LLM context`

The security-critical invariant is that no unauthorised or quarantined document text is returned for context assembly. In a production implementation, metadata pre-filtering should also be enforced in the vector database query to reduce unnecessary exposure and prevent timing/side-channel leakage.

## Integration contracts

The engine accepts a verified `Principal` and a list of `Document` candidates. A production adapter should construct these types only after verifying identity claims and trusted ingestion provenance. The engine is intentionally independent of a particular vector store or model provider.

## Operational requirements before production

- Replace body-supplied principal claims with OIDC/JWT or workload identity validation.
- Derive trust and classification labels from signed/controlled ingestion metadata.
- Add database-side tenant filters and verify them with integration tests.
- Add rate limiting, concurrency limits, structured telemetry, retention controls, and secret redaction.
- Evaluate scanner precision/recall against a versioned adversarial corpus.
- Add human review for quarantined content and a controlled false-positive release workflow.
