"""
EchoLaw: Ad-Hoc Query Interface
RAG retrieval against `echolaw_regulatory_corpus` to answer direct business owner questions.
Applies the mandatory disclaimer wrapper.
"""
from typing import Dict, Any, Optional
from server.core.output_formatter import DisclaimerGatedOutput, format_error
from server.api.profile_intake import MOCK_DB_PROFILES

def retrieve_from_corpus(query: str) -> list:
    """
    Mock RAG retrieval against ChromaDB.
    Reuses DebtMirror Day 11 vector search pattern.
    """
    if "FSSAI" in query:
        return [{"source": "FSSAI Circular No. 22/2021", "text": "Packaged spices sold online require a central FSSAI e-commerce license."}]
    return [{"source": "Generic Act Sec 1", "text": "General compliance guidelines."}]

def process_ad_hoc_query(user_id: str, query: str) -> Dict[str, Any]:
    """
    Generates a personalized, cited answer protected by the legal disclaimer.
    """
    try:
        # 1. Fetch Business Profile
        profile = MOCK_DB_PROFILES.get(user_id, {})
        profile_context = f"User is a {profile.get('sector_nic_code', 'unknown')} business."
        
        # 2. Retrieve Context
        documents = retrieve_from_corpus(query)
        citations = [doc["source"] for doc in documents]
        
        # 3. Generate Answer (Mocking Claude)
        # LLM prompt would enforce citing the sources exactly
        generated_answer = f"Based on {citations[0]}, yes, you require an FSSAI license for packaged spices. Profile check: {profile_context}"
        
        # 4. Apply Disclaimer Wrapper
        return DisclaimerGatedOutput(
            action_type="ad_hoc_answer",
            details={"citations": citations, "personalized": bool(profile)},
            raw_text=generated_answer
        ).to_payload()
        
    except Exception as e:
        return format_error(str(e))
