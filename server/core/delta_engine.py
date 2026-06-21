"""
EchoLaw: Delta Computation Engine
Uses Claude to compute the precise difference between the business baseline
and the new regulatory requirement.
"""
from typing import Dict, Any
from server.core.agentos_client import fetch_business_baseline, handoff_to_forgesign_redline, handoff_to_riteofway_filing
from server.core.output_formatter import DisclaimerGatedOutput, format_error

def compute_delta(user_id: str, update_text: str) -> Dict[str, Any]:
    """
    Mocking claude-opus-4-6 structured reasoning for delta computation.
    """
    baseline = fetch_business_baseline(user_id)
    
    try:
        # 1. Document Amendment Logic (ForgeSign)
        if "MSME payment strictly within 45 days" in update_text:
            # We look at baseline and see "Payment terms: 90 days"
            amendment = "Amend payment terms clause to 'Net 45 days' to comply with MSME Act."
            handoff_to_forgesign_redline(
                user_id, 
                "c1", 
                "Payment Terms", 
                "MSME Act 45-Day Mandate", 
                amendment
            )
            return DisclaimerGatedOutput(
                action_type="document_amendment_needed",
                details={"contract_id": "c1", "amendment": amendment},
                raw_text="Contract c1 violates the new 45-day MSME payment rule. Sent to ForgeSign for redlining."
            ).to_payload()
            
        # 2. Filing Required Logic (RiteOfWay)
        elif "New ITC-04 mandatory filing" in update_text:
            handoff_to_riteofway_filing(user_id, "gst_portal", "ITC-04", "2026-08-01")
            return DisclaimerGatedOutput(
                action_type="filing_required",
                details={"portal": "gst_portal", "form": "ITC-04"},
                raw_text="A new ITC-04 filing is required. Task handed off to RiteOfWay."
            ).to_payload()
            
        # 3. Deadline Tracked Logic (GhostCFO)
        elif "Extension of Income Tax deadline" in update_text:
            return DisclaimerGatedOutput(
                action_type="deadline_tracked",
                details={"new_date": "2026-09-30"},
                raw_text="The tax deadline was extended to Sep 30. GhostCFO calendar updated."
            ).to_payload()
            
        # 4. No Action
        else:
            return DisclaimerGatedOutput(
                action_type="no_action",
                details={},
                raw_text="Your existing setup is fully compliant with this circular. No action needed."
            ).to_payload()
            
    except Exception as e:
        return format_error(str(e))
