import pytest
from server.core.relevance_engine import compute_relevance_tier
from server.core.delta_engine import compute_delta
from server.core.agentos_client import handoff_to_forgesign_redline, handoff_to_riteofway_filing
from server.core.output_formatter import LEGAL_DISCLAIMER
from server.api.profile_intake import MOCK_DB_PROFILES

def test_milestone_end_to_end():
    """
    End-of-day milestone test proving the entire pipeline from relevance to handoff payload.
    """
    # 1. Setup Profiles
    nbfc_profile = {
        "sector_nic_code": "64990", 
        "turnover_bracket_cr": 150.0,
        "state": "MH"
    }
    
    textile_profile = {
        "sector_nic_code": "13111", 
        "turnover_bracket_cr": 15.0,
        "state": "GJ"
    }
    
    MOCK_DB_PROFILES["user_nbfc"] = nbfc_profile
    MOCK_DB_PROFILES["user_textile"] = textile_profile
    
    # 2. Ingest Circular
    rbi_circular_text = "Master Direction on NBFC Capital Adequacy. For NBFCs > 100Cr, MSME payment strictly within 45 days."
    
    # 3. Relevance Engine Testing
    tier_nbfc = compute_relevance_tier(nbfc_profile, rbi_circular_text)
    tier_textile = compute_relevance_tier(textile_profile, rbi_circular_text)
    
    assert tier_nbfc == "definite_match", "Failed: NBFC should definitely match."
    assert tier_textile == "no_match", "Failed: Textile exporter should not match NBFC rule."
    
    # 4. Delta Computation
    delta_nbfc = compute_delta("user_nbfc", rbi_circular_text)
    
    assert delta_nbfc["action_type"] == "document_amendment_needed"
    assert delta_nbfc["disclaimer_shown"] is True
    assert LEGAL_DISCLAIMER in delta_nbfc["message"], "Failed: Disclaimer not present verbatim."
    
    # 5. Handoff Payload Validation
    # Validate ForgeSign Schema
    fs_handoff = handoff_to_forgesign_redline(
        user_id="user_nbfc", 
        contract_id=delta_nbfc["details"]["contract_id"],
        clause_ref="Payment Terms",
        regulatory_citation="RBI Master Direction MSME 45 Days",
        suggested_amendment=delta_nbfc["details"]["amendment"],
        api_token="test_token"
    )
    
    assert fs_handoff["target"] == "ForgeSign"
    
    # Validate RiteOfWay Schema (on a dummy trigger)
    row_handoff = handoff_to_riteofway_filing(
        user_id="user_nbfc",
        portal="rbi_portal",
        form_type="Capital_Adequacy_Return",
        deadline="2026-07-31",
        api_token="test_token"
    )
    
    assert row_handoff["target"] == "RiteOfWay"
