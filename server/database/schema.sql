-- EchoLaw PostgreSQL Schema
-- Day 26: Regulatory Intelligence Agent

-- Note: We use UUIDs for primary keys to align with AgentOS standards.

CREATE TABLE IF NOT EXISTS business_profile (
    user_id UUID PRIMARY KEY,
    sector_nic_code VARCHAR(10) NOT NULL,
    state VARCHAR(50) NOT NULL,
    msme_classification VARCHAR(20) CHECK (msme_classification IN ('Micro', 'Small', 'Medium', 'Large')),
    licenses_held JSONB DEFAULT '[]', -- e.g., ["NBFC-ND", "FSSAI", "IEC"]
    turnover_bracket_cr NUMERIC NOT NULL -- Stored in Crores for easy > ₹5Cr thresholds
);

CREATE TABLE IF NOT EXISTS regulatory_update (
    update_id UUID PRIMARY KEY,
    regulator VARCHAR(50) NOT NULL, -- 'RBI', 'GST_COUNCIL', 'SEBI'
    publication_date DATE NOT NULL,
    full_text_ref VARCHAR(255) NOT NULL, -- ChromaDB document ID
    affected_sector_tags JSONB DEFAULT '[]',
    turnover_threshold_min_cr NUMERIC DEFAULT 0
);

CREATE TABLE IF NOT EXISTS relevance_match (
    match_id UUID PRIMARY KEY,
    user_id UUID REFERENCES business_profile(user_id) ON DELETE CASCADE,
    update_id UUID REFERENCES regulatory_update(update_id) ON DELETE CASCADE,
    matched_criteria JSONB NOT NULL, 
    is_borderline BOOLEAN DEFAULT false, -- Tuned to over-include for recall
    UNIQUE(user_id, update_id)
);

CREATE TABLE IF NOT EXISTS compliance_delta (
    delta_id UUID PRIMARY KEY,
    match_id UUID REFERENCES relevance_match(match_id) ON DELETE CASCADE,
    computed_action VARCHAR(50) CHECK (computed_action IN ('no_action', 'deadline_tracked', 'document_amendment_needed', 'filing_required')),
    action_details JSONB NOT NULL,
    
    -- ZERO TOLERANCE LEGAL BOUNDARY
    -- Any insert to this table MUST confirm the legal disclaimer was appended to the payload.
    -- This prevents the LLM or API from accidentally returning legal advice without the guardrail.
    disclaimer_shown BOOLEAN NOT NULL CHECK (disclaimer_shown = true)
);
