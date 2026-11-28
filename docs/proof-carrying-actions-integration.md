# Proof gate integration: RAGShield

RAGShield exposes an injected verifier boundary for sensitive document actions.
The gate binds the authenticated subject, tenant, audience, operation,
collection, ordered document IDs, query, policy version and approval to one
signed proof. It supports retrieve, export and delete as distinct actions.

The caller must authenticate subject and tenant independently; these values
must come from trusted middleware, never request JSON. The service must derive
document IDs from its server-side catalogue, resolve ACLs, and call this gate
immediately before the protected operation. The execution layer must hash the
same canonical payload that the gate hashes. For a retrieval, include the
actual resolved document IDs and query after server-side validation.

Run tests with pytest. This adapter does not replace retrieval ACLs, document
classification, prompt-injection screening, or data-loss prevention. A valid
proof is necessary but not sufficient: normal RAG policy checks still apply.
