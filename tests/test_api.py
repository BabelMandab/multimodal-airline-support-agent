from fastapi.testclient import TestClient

from app.main import app
from app.conversations import conversation_store

client = TestClient(app)


def test_homepage_is_served():
    response = client.get("/")
    assert response.status_code == 200
    assert "Airline Support" in response.text


def test_chat_creates_and_reuses_conversation():
    first = client.post(
        "/api/chat",
        json={"message": "Check flight AI202 on 2026-12-24"},
    )
    assert first.status_code == 200
    data = first.json()
    assert data["tools_used"][0]["name"] == "flight_status"
    assert "gate A12" in data["answer"]

    second = client.post(
        "/api/chat",
        json={"message": "And what is the gate?", "conversation_id": data["conversation_id"]},
    )
    assert second.status_code == 200
    assert second.json()["context_messages"] >= 2
    assert "gate A12" in second.json()["answer"]

    client.delete("/api/conversations/" + data["conversation_id"])


def test_attachment_rejects_unsupported_mime_type():
    response = client.post(
        "/api/chat/attachment",
        data={"message": "Describe this"},
        files={"image": ("file.txt", b"not an image", "text/plain")},
    )
    assert response.status_code == 415


def test_attachment_checks_signature_and_handles_demo_image():
    invalid = client.post(
        "/api/chat/attachment",
        data={"message": "Describe this"},
        files={"image": ("fake.png", b"not a png", "image/png")},
    )
    assert invalid.status_code == 400

    valid = client.post(
        "/api/chat/attachment",
        data={"message": "What is in this image?"},
        files={"image": ("sample.png", b"\x89PNG\r\n\x1a\nDemo", "image/png")},
    )
    assert valid.status_code == 200
    assert valid.json()["attachment_processed"] is False
    assert "image understanding is not enabled" in valid.json()["answer"].lower()
    client.delete("/api/conversations/" + valid.json()["conversation_id"])



def test_requests_include_a_request_id_header():
    response = client.get("/health")
    assert response.status_code == 200
    assert len(response.headers["X-Request-ID"]) == 32


def test_metrics_endpoint_exposes_aggregated_counts():
    client.get("/health")
    response = client.get("/metrics")
    assert response.status_code == 200
    assert response.json()["requests_total"] >= 1
    assert "average_latency_ms" in response.json()
