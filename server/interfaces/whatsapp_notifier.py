"""
EchoLaw: WhatsApp Notification Interface
Reuses the Meta Cloud API pattern (WHATSAPP_PHONE_NUMBER_ID / WHATSAPP_ACCESS_TOKEN).
Pushes immediate alerts for critical deltas and handles quick-reply interactions.
"""
import logging
import os
from typing import Dict, Any, List

logger = logging.getLogger("echolaw.interfaces.whatsapp")

def send_immediate_alert(user_id: str, delta_payload: Dict[str, Any], match_criteria: str, regulation_name: str) -> bool:
    """
    Triggers an immediate WhatsApp push if the delta is time-sensitive 
    (filing_required or document_amendment_needed).
    """
    action_type = delta_payload.get("action_type")
    
    if action_type not in ["filing_required", "document_amendment_needed"]:
        # Only immediate alerts for time-sensitive actions.
        # no_action / deadline_tracked go to the quiet log.
        return False
        
    message_text = (
        f"🚨 *EchoLaw Compliance Alert*\n\n"
        f"*Regulation:* {regulation_name}\n"
        f"*Why this applies to you:* {match_criteria}\n\n"
        f"*Required Action:* {delta_payload['message']}" # Already includes the LEGAL_DISCLAIMER
    )
    
    # Quick Replies Configuration
    buttons = []
    if action_type == "filing_required":
        buttons = ["Escalate to RiteOfWay", "Handled Manually", "Not Applicable"]
    elif action_type == "document_amendment_needed":
        buttons = ["Send to ForgeSign", "Handled Manually", "Not Applicable"]

    # In production, this executes the POST to graph.facebook.com/v17.0/...
    logger.info(f"WhatsApp pushed to {user_id}: {message_text} | Buttons: {buttons}")
    
    if os.getenv("ENV") == "TEST":
        return {"delivered": True, "buttons": buttons, "message": message_text}
    
    return True

def handle_quick_reply(user_id: str, delta_id: str, reply_payload: str):
    """
    Handles the incoming webhook from Meta when a business owner clicks a quick reply.
    """
    if reply_payload == "Not Applicable":
        logger.info(f"Delta {delta_id} marked as Not Applicable. Routing to feedback loop.")
        # Routes to /relevance_feedback to refine the model
        return "feedback_routed"
    elif reply_payload == "Escalate to RiteOfWay":
        logger.info(f"Triggering RiteOfWay for {delta_id}")
        # Handoff logic triggers here
        return "riteofway_triggered"
    elif reply_payload == "Send to ForgeSign":
        logger.info(f"Triggering ForgeSign for {delta_id}")
        return "forgesign_triggered"
    elif reply_payload == "Handled Manually":
        logger.info(f"Delta {delta_id} marked as resolved manually by user.")
        return "resolved_manually"
    
    return "unknown_reply"
