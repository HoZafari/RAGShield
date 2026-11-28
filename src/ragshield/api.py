from __future__ import annotations

import hashlib
import json
import os

from fastapi import FastAPI, Header, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field

from ragshield.engine import RAGSecurityEngine
from ragshield.models import Document, Principal

app = FastAPI(title="RAGShield", version="0.2.0", description="Security control plane for RAG retrieval pipelines")
engine = RAGSecurityEngine()


class DocumentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    document_id: str = Field(min_length=1, max_length=128)
    tenant_id: str = Field(min_length=1, max_length=128)
    owner: str = Field(min_length=1, max_length=128)
    text: str = Field(min_length=1, max_length=250_000)
    classification: str = Field(default="internal", max_length=32)


class RetrievalInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    candidates: list[DocumentInput] = Field(max_length=100)


def _principal_registry() -> dict[str, dict]:
    raw = os.environ.get("RAGSHIELD_PRINCIPALS_JSON", "")
    if not raw:
        return {}
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=503, detail="Principal registry configuration is invalid") from exc
    if not isinstance(value, dict):
        raise HTTPException(status_code=503, detail="Principal registry must be a JSON object")
    return value


def resolve_principal(authorization: str | None) -> Principal:
    """Resolve a bearer credential against server-side, hash-keyed principal claims.

    Registry format: {sha256_hex(bearer_token): {subject, tenant_id, roles}}.
    Never accept identity, tenant or roles from the request body.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Bearer credential required")
    token = authorization[7:].strip()
    if not token or len(token) > 4096:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid bearer credential")
    digest = hashlib.sha256(token.encode("utf-8")).hexdigest()
    claims = _principal_registry().get(digest)
    if not isinstance(claims, dict):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid bearer credential")
    subject, tenant_id, roles = claims.get("subject"), claims.get("tenant_id"), claims.get("roles", [])
    if not isinstance(subject, str) or not subject or not isinstance(tenant_id, str) or not tenant_id:
        raise HTTPException(status_code=503, detail="Principal registry entry is malformed")
    if not isinstance(roles, list) or any(not isinstance(role, str) for role in roles):
        raise HTTPException(status_code=503, detail="Principal registry roles are malformed")
    return Principal(subject, tenant_id, frozenset(roles))


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ragshield", "version": "0.2.0"}


@app.post("/v1/retrieval/evaluate")
def evaluate(payload: RetrievalInput, authorization: str | None = Header(default=None)) -> dict:
    principal = resolve_principal(authorization)
    try:
        # Trust is not accepted from API input. API candidates are always untrusted.
        documents = [Document(**item.model_dump(), trusted=False) for item in payload.candidates]
        decision = engine.evaluate_retrieval(principal, documents)
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail="Invalid retrieval input") from exc
    return {
        "allowed": decision.allowed,
        "reason": decision.reason,
        "risk_score": decision.risk_score,
        "results": [result.__dict__ for result in decision.results],
        "findings": [finding.__dict__ for finding in decision.findings],
    }
