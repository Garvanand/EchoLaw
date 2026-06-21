"""
EchoLaw: Round-Trip Status Sync Webhook
Receives callbacks from ForgeSign and RiteOfWay when their downstream
tasks are completed, providing a unified status dashboard for the user.
"""
from fastapi import APIRouter, HTTPException, Header
from pydantic import BaseModel
import os

router = APIRouter()

class RoundTripSyncPayload(BaseModel):
    delta_id: str
    target_agent: str # "ForgeSign" or "RiteOfWay"
    status: str # "completed", "failed", "pending_user_signature"
    completion_details: str

# Mock DB tracking delta states
MOCK_DELTA_STATES = {
    "delta_c1_msme": {"status": "pending_forgesign_redline"},
    "delta_d1_itc04": {"status": "pending_riteofway_filing"}
}

@router.post("/agent_sync")
async def receive_status_sync(payload: RoundTripSyncPayload, x_agentos_service_token: str = Header(...)):
    """
    Updates the local compliance_delta row so the business owner sees
    the finalized status in EchoLaw without navigating to 3 different dashboards.
    """
    if os.getenv("ENV") != "TEST" and x_agentos_service_token != os.getenv("AGENTOS_SERVICE_TOKEN"):
        raise HTTPException(status_code=403, detail="Invalid AgentOS Token")
        
    if payload.delta_id not in MOCK_DELTA_STATES:
        raise HTTPException(status_code=404, detail="Delta ID not found")
        
    # Apply the unified status update
    new_status = f"{payload.target_agent.lower()}_{payload.status}"
    MOCK_DELTA_STATES[payload.delta_id]["status"] = new_status
    
    return {"status": "success", "synced_state": new_status}
