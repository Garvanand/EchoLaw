import pytest
from server.core.relevance_engine import compute_relevance_tier

def test_relevance_clear_match():
    # Scenario: NBFC with 150Cr turnover against an NBFC > 100Cr circular
    profile = {"sector_nic_code": "64990", "turnover_bracket_cr": 150.0}
    text = "Regulatory update for NBFC with turnover > 100Cr"
    
    tier = compute_relevance_tier(profile, text)
    assert tier == "definite_match"

def test_relevance_clear_non_match():
    # Scenario: Restaurant (FSSAI) against NBFC circular
    profile = {"sector_nic_code": "56101", "turnover_bracket_cr": 2.0}
    text = "Regulatory update for NBFC with turnover > 100Cr"
    
    tier = compute_relevance_tier(profile, text)
    assert tier == "no_match" # Sector mismatch hard rejects

def test_relevance_borderline_inclusion():
    # Scenario: 18 employees against a PF rule triggering at 20 employees
    # Over-inclusion principle: 18 is close to 20, should surface as unlikely_but_flagged
    profile = {"sector_nic_code": "ALL", "employee_count": 18}
    text = "Mandatory PF Contribution for establishments > 20 employees"
    
    tier = compute_relevance_tier(profile, text)
    assert tier == "unlikely_but_flagged"
