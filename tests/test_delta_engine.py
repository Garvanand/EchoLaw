import pytest
from server.core.delta_engine import compute_delta
from server.core.output_formatter import LEGAL_DISCLAIMER, format_error

def test_delta_no_action():
    res = compute_delta("user_123", "Some generic update that doesn't trigger triggers")
    assert res["action_type"] == "no_action"
    assert LEGAL_DISCLAIMER in res["message"]
    assert res["disclaimer_shown"] is True

def test_delta_deadline_tracked():
    res = compute_delta("user_123", "Extension of Income Tax deadline")
    assert res["action_type"] == "deadline_tracked"
    assert LEGAL_DISCLAIMER in res["message"]

def test_delta_document_amendment():
    res = compute_delta("user_123", "MSME payment strictly within 45 days")
    assert res["action_type"] == "document_amendment_needed"
    assert "ForgeSign" in res["message"]
    assert LEGAL_DISCLAIMER in res["message"]

def test_delta_filing_required():
    res = compute_delta("user_123", "New ITC-04 mandatory filing")
    assert res["action_type"] == "filing_required"
    assert "RiteOfWay" in res["message"]
    assert LEGAL_DISCLAIMER in res["message"]

def test_delta_error_state_disclaimer_presence():
    """Confirms even an exception crash includes the legal disclaimer."""
    res = format_error("LLM timeout or structured extraction failure")
    assert res["action_type"] == "error"
    assert LEGAL_DISCLAIMER in res["message"]
    assert res["disclaimer_shown"] is True
