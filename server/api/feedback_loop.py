"""
EchoLaw: Feedback Loop
Captures user corrections when EchoLaw flags an irrelevant update.
"""
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class RelevanceFeedback(BaseModel):
    user_id: str
    update_id: str
    is_applicable: bool
    reason: str

# Mock DB
MOCK_FEEDBACK_DB = []

@router.post("/relevance_feedback")
async def capture_feedback(feedback: RelevanceFeedback):
    """
    Captures why a business owner marked a flagged match as irrelevant.
    Used to refine future matching *for this specific profile*, not globally.
    """
    MOCK_FEEDBACK_DB.append(feedback.model_dump())
    # In production, this reason is vectorized and appended to the business's
    # negative-match history for context-aware RAG during the next relevance check.
    return {"status": "captured", "message": "Feedback integrated for your entity."}
