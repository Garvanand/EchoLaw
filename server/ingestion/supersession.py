"""
EchoLaw: Supersession & Deduplication Engine
Detects when a newly ingested regulatory update amends, supersedes, or repeals a prior circular.
"""
import re
import logging
from typing import Dict, Optional, List

logger = logging.getLogger("echolaw.ingestion.supersession")

# Mock DB for regulatory updates
MOCK_REGULATORY_UPDATES = {}

def extract_superseded_reference(full_text: str) -> Optional[str]:
    """
    Uses regex (or an LLM fallback in production) to find explicit amendment markers.
    e.g. 'This circular supersedes RBI/2023-24/104 dated May 10, 2023'
    """
    # Simple regex looking for common legal drafting patterns
    patterns = [
        r"(?:supersedes|amends|modifies) circular (?:No\.\s*)?([A-Z0-9/\-]+)",
        r"in partial modification of (?:our )?circular (?:No\.\s*)?([A-Z0-9/\-]+)"
    ]
    
    for pattern in patterns:
        match = re.search(pattern, full_text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return None

def process_and_link_update(update_payload: Dict[str, str]) -> Dict[str, str]:
    """
    Ingests an update, checks if it amends a previous one, and establishes the link.
    """
    update_id = update_payload["update_id"]
    circular_no = update_payload["circular_no"]
    full_text = update_payload["full_text"]
    
    amends_circular_no = extract_superseded_reference(full_text)
    
    # Store in DB
    MOCK_REGULATORY_UPDATES[circular_no] = {
        "update_id": update_id,
        "circular_no": circular_no,
        "full_text": full_text,
        "amends_circular_no": amends_circular_no
    }
    
    if amends_circular_no:
        logger.info(f"[{update_payload['regulator']}] Linked Amendment: {circular_no} amends {amends_circular_no}")
    else:
        logger.info(f"[{update_payload['regulator']}] Ingested Base Update: {circular_no}")
        
    return MOCK_REGULATORY_UPDATES[circular_no]
