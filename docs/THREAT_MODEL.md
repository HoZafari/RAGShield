# RAGShield threat model

## Scope and assumptions

RAGShield is a retrieval-time security layer between a host application's retrieval backend and LLM context assembly. The host application authenticates users and supplies candidate documents. The security layer enforces tenant and classification policy before content is returned.

## Assets

- Tenant-isolated documents and embeddings.
- Confidential and restricted business information.
- API keys, access tokens, passwords and personal data embedded in documents.
- System/developer instructions and tool permissions in downstream agent workflows.
- Retrieval decisions and security findings.

## Trust boundaries

1. Identity provider to host application: principal claims must be authenticated and integrity-protected.
2. Ingestion pipeline to document store: provenance and `trusted` status must be controlled, not user-editable.
3. Vector/search backend to RAGShield: retrieved content is untrusted input, regardless of its storage location.
4. RAGShield to LLM context builder: only authorised and policy-cleared content may cross this boundary.
5. Security telemetry: evidence excerpts may themselves contain sensitive data and require access/retention controls.

## Threats and controls

| Threat | Control in reference implementation | Residual risk |
|---|---|---|
| Cross-tenant retrieval | Exact tenant match before release | Upstream identity spoofing if host does not authenticate principal |
| Privilege escalation via document classification | Classification allowlist; sensitive role required | Role lifecycle and entitlement governance are external |
| Poisoned retrieval content | Explainable content scanner; quarantine high-risk untrusted documents | Semantic attacks and novel payloads may evade patterns |
| Secret leakage in retrieved documents | Credential-pattern and email indicators | Incomplete DLP coverage; context-specific secrets may be missed |
| Oversized content / resource exhaustion | Input length limits | Rate limiting and concurrency controls belong at deployment edge |
| Forged provenance | Trust flag documented as ingestion-owned | Current demo API does not cryptographically attest provenance |

## Security invariants

- A principal must never receive a document from another tenant.
- Unknown classifications must fail closed.
- Confidential and restricted documents require an explicit sensitive-data role.
- Untrusted high-risk content must not be released to context assembly.
- Detection findings are signals, never authorisation grants.

## Validation plan

Run `pytest` to execute policy and API regression tests. Before production integration, add provider-specific vector-store tests, identity-token validation tests, adversarial corpus evaluation, DLP precision/recall measurements, concurrency/rate-limit tests, and an external security review.
