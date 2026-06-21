import pytest
import os
from fastapi.testclient import TestClient
from server.main import app

client = TestClient(app)

def setup_module(module):
    os.environ["ENV"] = "TEST"

def test_round_trip_sync_success():
    payload = {
        "delta_id": "delta_c1_msme",
        "target_agent": "ForgeSign",
        "status": "completed",
        "completion_details": "Redline generated and signed by user."
    }
    
    headers = {"X-AgentOS-Service-Token": "mock_token"}
    response = client.post("/api/v1/internal/agent_sync", json=payload, headers=headers)
    
    assert response.status_code == 200
    assert response.json()["synced_state"] == "forgesign_completed"

def test_round_trip_sync_invalid_delta():
    payload = {
        "delta_id": "delta_invalid",
        "target_agent": "RiteOfWay",
        "status": "completed",
        "completion_details": "Filed successfully."
    }
    
    headers = {"X-AgentOS-Service-Token": "mock_token"}
    response = client.post("/api/v1/internal/agent_sync", json=payload, headers=headers)
    
    assert response.status_code == 404
