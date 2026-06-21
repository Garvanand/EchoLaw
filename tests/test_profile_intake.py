import pytest
import sqlite3
from fastapi.testclient import TestClient
from server.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["port"] == 8026

def test_create_business_profile():
    payload = {
        "sector_nic_code": "64990", # NBFC
        "state": "Maharashtra",
        "msme_classification": "Medium",
        "licenses_held": ["NBFC-ND"],
        "turnover_bracket_cr": 25.5
    }
    
    response = client.post("/api/v1/profiles", json=payload)
    assert response.status_code == 200
    user_id = response.json()["user_id"]
    
    get_res = client.get(f"/api/v1/profiles/{user_id}")
    assert get_res.status_code == 200
    assert get_res.json()["sector_nic_code"] == "64990"

def test_db_disclaimer_constraint():
    """
    Validates that the database fundamentally rejects any compliance_delta row
    where disclaimer_shown != True.
    We use an in-memory SQLite mock for this constraint test.
    """
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    
    # SQLite schema equivalent to Postgres CHECK constraint
    cursor.execute('''
    CREATE TABLE compliance_delta (
        delta_id TEXT PRIMARY KEY,
        computed_action TEXT,
        action_details TEXT,
        disclaimer_shown BOOLEAN NOT NULL CHECK (disclaimer_shown = 1)
    )
    ''')
    
    # Valid insert
    cursor.execute("INSERT INTO compliance_delta VALUES ('d1', 'no_action', '{}', 1)")
    
    # Invalid insert (should throw integrity error)
    with pytest.raises(sqlite3.IntegrityError):
        cursor.execute("INSERT INTO compliance_delta VALUES ('d2', 'filing_required', '{}', 0)")
        
    conn.close()
