from __future__ import annotations

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from ragshield.engine import RAGSecurityEngine
from ragshield.models import Document, Principal

app = FastAPI(title="RAGShield", version="0.1.0", description="Security control plane for RAG retrieval pipelines")
engine = RAGSecurityEngine()


class DocumentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    document_id: str = Field(min_length=1, max_length=128)
    tenant_id: str = Field(min_length=1, max_length=128)
    owner: str = Field(min_length=1, max_length=128)
    text: str = Field(min_length=1, max_length=250_000)
    classification: str = "internal"
    trusted: bool = False


class PrincipalInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    subject: str = Field(min_length=1, max_length=128)
    tenant_id: str = Field(min_length=1, max_length=128)
    roles: set[str] = set()


class RetrievalInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    principal: PrincipalInput
    candidates: list[DocumentInput] = Field(max_length=100)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ragshield", "version": "0.1.0"}


@app.post("/v1/retrieval/evaluate")
def evaluate(payload: RetrievalInput) -> dict:
    try:
        principal = Principal(payload.principal.subject, payload.principal.tenant_id,
                              frozenset(payload.principal.roles))
        documents = [Document(**item.model_dump()) for item in payload.candidates]
        decision = engine.evaluate_retrieval(principal, documents)
    except (TypeError, ValueError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {
        "allowed": decision.allowed,
        "reason": decision.reason,
        "risk_score": decision.risk_score,
        "results": [result.__dict__ for result in decision.results],
        "findings": [finding.__dict__ for finding in decision.findings],
    }
