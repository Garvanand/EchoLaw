import pytest
from server.ingestion.rbi_ingestion import ingest_rbi_circular
from server.ingestion.supersession import MOCK_REGULATORY_UPDATES

def test_supersession_linking():
    """
    Proves that a new circular amending a prior one is correctly linked
    and not treated as a fresh independent event.
    """
    # 1. Ingest Base Circular
    base_text = "This is the master direction on NBFC capital adequacy."
    ingest_rbi_circular("RBI/2023-24/01", "2023-04-01", base_text)
    
    # 2. Ingest Amendment Circular
    amendment_text = "This circular amends circular No. RBI/2023-24/01 dated April 1, 2023. Capital adequacy is now 15%."
    amendment = ingest_rbi_circular("RBI/2024-25/10", "2024-06-15", amendment_text)
    
    # Validate Link
    assert amendment["amends_circular_no"] == "RBI/2023-24/01"
    
    # Ensure it is tracked in the DB correctly
    db_record = MOCK_REGULATORY_UPDATES["RBI/2024-25/10"]
    assert db_record["amends_circular_no"] == "RBI/2023-24/01"

def test_base_circular_no_amendment():
    base_text = "This is a brand new rule on digital lending."
    res = ingest_rbi_circular("RBI/2024-25/99", "2024-06-20", base_text)
    assert res["amends_circular_no"] is None
