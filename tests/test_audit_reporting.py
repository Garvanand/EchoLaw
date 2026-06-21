import pytest
import os
from fastapi.testclient import TestClient
from server.main import app

client = TestClient(app)

def test_get_historical_log():
    response = client.get("/api/v1/audit/audit_log/user_123")
    assert response.status_code == 200
    data = response.json()
    assert len(data["logs"]) == 2
    # Ensure "no_action" checks are included for audit evidence
    assert any(log["delta_outcome"] == "no_action" for log in data["logs"])

def test_get_compliance_health():
    response = client.get("/api/v1/audit/health_summary/user_123")
    assert response.status_code == 200
    data = response.json()
    assert data["open_deltas"] == 1
    assert data["action_items"][0]["regulation"] == "GST Circular 105"

def test_export_pdf_report():
    response = client.get("/api/v1/audit/export/user_123/pdf?start_date=2026-06-01&end_date=2026-06-30")
    assert response.status_code == 200
    assert "success" in response.json()["status"]
    
    file_path = "/tmp/user_123_compliance_2026-06-01_to_2026-06-30.pdf"
    assert os.path.exists(file_path)
    
    with open(file_path, "r") as f:
        content = f.read()
        assert "no_action" in content
        assert "DISCLAIMER" in content
