import pytest
from server.ingestion.system_updates import detect_system_reference_update, approve_system_update, SYSTEM_UPDATE_QUEUE
from server.core.reference_data import get_active_version, get_msme_threshold
from server.core.delta_engine import compute_delta

def test_system_reference_update_loop():
    # 1. Ingest a circular that changes MSME limits
    payload = {
        "update_id": "sys_99",
        "full_text": "Gazette: revising MSME investment limits for small enterprises. Turnover limit for small enterprises is increased to 100Cr."
    }
    
    # 2. Detect the event
    event = detect_system_reference_update(payload)
    assert event is not None
    assert event["type"] == "system_reference_update"
    assert event["status"] == "pending_human_review"
    
    # 3. Ensure the active version has NOT auto-updated
    assert get_active_version() == "v2020_onwards"
    
    # 4. Human Review & Approval
    new_thresholds = {
        "Micro": {"investment_cr": 1.0, "turnover_cr": 5.0},
        "Small": {"investment_cr": 20.0, "turnover_cr": 100.0}, # The new limit
        "Medium": {"investment_cr": 50.0, "turnover_cr": 250.0}
    }
    
    res = approve_system_update("sys_99", "v2026_update", new_thresholds)
    assert res is True
    
    # 5. Ensure the active version IS NOW updated
    assert get_active_version() == "v2026_update"
    assert get_msme_threshold("v2026_update")["Small"]["turnover_cr"] == 100.0

def test_audit_version_locking():
    # Delta engine computations must lock the version used
    res = compute_delta("user_123", "Extension of Income Tax deadline")
    assert "reference_version_used" in res
    assert res["reference_version_used"] == "v2026_update" # Because we just updated it above
