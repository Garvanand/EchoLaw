"""
EchoLaw: System Reference Updates
Detects when an ingested regulatory update changes the foundational 
thresholds EchoLaw uses to determine relevance (e.g. MSME limits).
"""
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger("echolaw.ingestion.system_updates")

# Mock queue for human review
SYSTEM_UPDATE_QUEUE = []

def detect_system_reference_update(update_payload: Dict[str, str]) -> Optional[Dict[str, Any]]:
    """
    Analyzes ingested text. If it alters MSME or generic NIC mappings,
    it flags a system_reference_update instead of a normal business delta.
    """
    full_text = update_payload["full_text"]
    
    # Simple regex/keyword check mimicking LLM
    if "revising MSME investment limits" in full_text or "turnover limit for small enterprises is increased" in full_text:
        event = {
            "update_id": update_payload["update_id"],
            "type": "system_reference_update",
            "status": "pending_human_review",
            "suggested_change": "MSME turnover limit change detected. Review required."
        }
        SYSTEM_UPDATE_QUEUE.append(event)
        logger.warning(f"SYSTEM UPDATE DETECTED: {event['suggested_change']} (Update ID: {event['update_id']})")
        return event
        
    return None

def approve_system_update(update_id: str, new_version_tag: str, new_thresholds: Dict[str, Any]):
    """
    Called by an admin to approve the pending update and commit it to the reference data.
    """
    for event in SYSTEM_UPDATE_QUEUE:
        if event["update_id"] == update_id:
            event["status"] = "approved"
            # In production, this writes to the reference_data DB tables
            logger.info(f"System update {update_id} approved. New active version: {new_version_tag}")
            from server.core.reference_data import apply_new_threshold_version
            apply_new_threshold_version(new_version_tag, new_thresholds)
            return True
    return False
