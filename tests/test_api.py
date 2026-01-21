from app.schemas import Verdict

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_moderate_clean_text(client):
    payload = {"text": "This is a safe message."}
    response = client.post("/v1/moderate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == Verdict.CLEAN

def test_moderate_scam_keyword(client):
    payload = {"text": "Please send money via CashApp to me."}
    response = client.post("/v1/moderate", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["verdict"] == Verdict.BLOCK
    assert "scam_keyword_match" in data["reasons"]

def test_moderate_missing_input(client):
    response = client.post("/v1/moderate", json={})
    assert response.status_code == 400
