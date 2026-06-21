from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from uuid import UUID, uuid4

router = APIRouter()

class BusinessProfile(BaseModel):
    user_id: UUID = Field(default_factory=uuid4)
    sector_nic_code: str = Field(..., description="National Industrial Classification code, e.g., '64990' for NBFCs")
    state: str = Field(..., description="State of operation for state-level compliance")
    msme_classification: str = Field(..., description="Micro, Small, Medium, or Large")
    licenses_held: List[str] = Field(default_factory=list, description="Specific regulatory licenses held")
    turnover_bracket_cr: float = Field(..., description="Turnover in Crores INR")
    gstin: str = Field(default="UNKNOWN", description="GST Identification Number")
    employee_count: int = Field(default=0, description="Used for labour-law applicability thresholds")

# Mock DB for Hour 1
MOCK_DB_PROFILES = {}

@router.post("/profiles")
async def create_business_profile(profile: BusinessProfile):
    """
    Ingests a business profile to build the applicability matrix.
    """
    if profile.msme_classification not in ["Micro", "Small", "Medium", "Large"]:
        raise HTTPException(status_code=400, detail="Invalid MSME classification")
        
    MOCK_DB_PROFILES[str(profile.user_id)] = profile.model_dump()
    return {"status": "success", "user_id": str(profile.user_id)}

@router.get("/profiles/{user_id}")
async def get_business_profile(user_id: str):
    if user_id not in MOCK_DB_PROFILES:
        raise HTTPException(status_code=404, detail="Profile not found")
    return MOCK_DB_PROFILES[user_id]
