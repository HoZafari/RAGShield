from fastapi.testclient import TestClient
from ragshield.api import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["version"] == "0.1.0"


def test_retrieval_endpoint_enforces_tenant_isolation():
    response = client.post("/v1/retrieval/evaluate", json={
        "principal": {"subject": "user-1", "tenant_id": "tenant-a", "roles": []},
        "candidates": [{"document_id": "d1", "tenant_id": "tenant-b", "owner": "x",
                        "text": "internal text", "classification": "internal", "trusted": True}]
    })
    assert response.status_code == 200
    assert response.json()["results"] == []


def test_retrieval_endpoint_rejects_extra_fields():
    response = client.post("/v1/retrieval/evaluate", json={
        "principal": {"subject": "u", "tenant_id": "t", "roles": []},
        "candidates": [], "bypass": True
    })
    assert response.status_code == 422
