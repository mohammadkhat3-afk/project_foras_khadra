from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert "provider" in payload


def test_examples_endpoint():
    response = client.get("/api/examples")
    assert response.status_code == 200
    assert len(response.json()["examples"]) >= 1


def test_analyze_endpoint_with_demo_fallback(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    sample_text = (
        "تعلن مؤسسة تعليمية عن منحة تدريبية للشباب في مجال الطاقة المتجددة والاستدامة. "
        "تشمل الفرصة جلسات تعليمية وورش عمل وإرشاد مهني، ويجب إرسال السيرة الذاتية ورسالة دافع قبل آخر موعد للتقديم."
    )
    response = client.post("/api/analyze", json={"text": sample_text, "language": "ar"})
    assert response.status_code == 200
    payload = response.json()
    assert payload["summary"]
    assert payload["opportunity_type"]
    assert isinstance(payload["tags"], list)
    assert 0 <= payload["confidence"] <= 1
