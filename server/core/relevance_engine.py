"""
EchoLaw: Relevance Filtering Engine
The highest-leverage component. Computes the applicability delta between a 
regulatory update and a specific business profile.
"""
from typing import Dict, Any

def extract_applicability_criteria(full_text: str) -> Dict[str, Any]:
    """
    Mocking claude-opus-4-6 structured extraction of applicability bounds.
    """
    # For testing, we derive mock criteria based on keywords
    if "NBFC" in full_text and "> 100Cr" in full_text:
        return {"sector_nic_codes": ["64990"], "min_turnover_cr": 100.0, "required_licenses": []}
    elif "PF Contribution" in full_text and "> 20 employees" in full_text:
        return {"sector_nic_codes": ["ALL"], "min_employees": 20, "required_licenses": []}
    elif "FSSAI Food handlers" in full_text:
        return {"sector_nic_codes": ["ALL"], "required_licenses": ["FSSAI"]}
    else:
        # Generic borderline case
        return {"sector_nic_codes": ["ALL"], "min_turnover_cr": 0}

def compute_relevance_tier(profile: Dict[str, Any], update_text: str) -> str:
    """
    Tiers: definite_match, likely_match, unlikely_but_flagged, no_match
    Over-inclusion bias: Borderline cases are surfaced, never silently dropped.
    """
    criteria = extract_applicability_criteria(update_text)
    
    score = 0
    total_checks = 0
    
    # Check Sector
    total_checks += 1
    if "ALL" in criteria.get("sector_nic_codes", []):
        score += 1
    elif profile.get("sector_nic_code") in criteria.get("sector_nic_codes", []):
        score += 1
    else:
        return "no_match" # Hard rejection on sector mismatch
        
    # Check Turnover
    if "min_turnover_cr" in criteria:
        total_checks += 1
        if profile.get("turnover_bracket_cr", 0) >= criteria["min_turnover_cr"]:
            score += 1
        elif profile.get("turnover_bracket_cr", 0) >= (criteria["min_turnover_cr"] * 0.8):
            # Over-inclusion boundary: within 20% of threshold
            score += 0.5 
            
    # Check Employees
    if "min_employees" in criteria:
        total_checks += 1
        if profile.get("employee_count", 0) >= criteria["min_employees"]:
            score += 1
        elif profile.get("employee_count", 0) >= (criteria["min_employees"] - 5):
            score += 0.5
            
    # Check Licenses
    if criteria.get("required_licenses"):
        total_checks += 1
        has_license = any(lic in profile.get("licenses_held", []) for lic in criteria["required_licenses"])
        if has_license:
            score += 1
        else:
            return "no_match" # Hard rejection if missing required license
            
    ratio = score / total_checks if total_checks > 0 else 1.0
    
    if ratio == 1.0:
        return "definite_match"
    elif ratio >= 0.8:
        return "likely_match"
    elif ratio > 0.0:
        return "unlikely_but_flagged"
    
    return "no_match"
