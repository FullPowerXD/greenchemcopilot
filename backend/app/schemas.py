from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ChemicalOut(BaseModel):
    id: int
    name: str
    formula: Optional[str] = None
    cas_number: Optional[str] = None
    smiles: Optional[str] = None
    concentration: Optional[str] = None
    toxicity_score: float
    environmental_score: float
    biodegradability_score: float
    green_score: float
    pubchem_cid: Optional[int] = None
    risk_level: str
    molecular_weight: Optional[float] = None
    log_p: Optional[float] = None
    h_bond_donors: Optional[int] = None
    h_bond_acceptors: Optional[int] = None
    rotatable_bonds: Optional[int] = None
    deepchem_toxicity: Optional[float] = None
    deepchem_env_hazard: Optional[float] = None

    class Config:
        from_attributes = True


class RecommendationOut(BaseModel):
    id: int
    recommendation_type: str
    title: str
    description: str
    scientific_explanation: str
    source_chunk: Optional[str] = None
    confidence_score: float
    uncertainty_level: Optional[str] = "MEDIUM"
    limitations: Optional[str] = None
    scientific_source: Optional[str] = None
    is_validated: str
    validation_status: Optional[str] = "PENDING"
    validation_message: Optional[str] = None
    chemical_id: Optional[int] = None
    prompt_version: Optional[str] = "1.0"

    class Config:
        from_attributes = True


class AuditEntry(BaseModel):
    step_name: str
    step_order: int
    input_data: Optional[str] = None
    output_data: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class AnalysisOut(BaseModel):
    id: int
    title: str
    status: str
    pdf_filename: Optional[str] = None
    extracted_text: Optional[str] = None
    human_decision: Optional[str] = None
    decision_notes: Optional[str] = None
    overall_green_score: Optional[float] = None
    docx_score: Optional[float] = None
    atom_economy: Optional[float] = None
    waste_score: Optional[float] = None
    energy_score: Optional[float] = None
    yield_score: Optional[float] = None
    e_factor: Optional[float] = None
    created_at: datetime
    updated_at: datetime
    chemicals: List[ChemicalOut] = []
    recommendations: List[RecommendationOut] = []
    audit_trail: List[AuditEntry] = []

    class Config:
        from_attributes = True


class AnalysisListItem(BaseModel):
    id: int
    title: str
    status: str
    overall_green_score: Optional[float] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ValidationRequest(BaseModel):
    decision: str
    notes: Optional[str] = None
    edited_recommendations: Optional[str] = None


class KnowledgeDocOut(BaseModel):
    id: int
    filename: str
    document_type: str
    chunk_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class KnowledgeStats(BaseModel):
    total_documents: int
    total_chunks: int
    document_types: dict


class ScoreResponse(BaseModel):
    chemical_id: int
    chemical_name: str
    toxicity_score: float
    environmental_score: float
    biodegradability_score: float
    green_score: float
    safety_score: Optional[float] = None
    weights_used: Optional[dict] = None
