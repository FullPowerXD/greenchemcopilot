import datetime
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from app.database import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), default="Untitled Analysis")
    status = Column(String(50), default="uploaded")
    pdf_filename = Column(String(255))
    extracted_text = Column(Text, default="")
    human_decision = Column(String(50), nullable=True)
    decision_notes = Column(Text, nullable=True)
    overall_green_score = Column(Float, nullable=True)
    docx_score = Column(Float, nullable=True)
    atom_economy = Column(Float, nullable=True)
    waste_score = Column(Float, nullable=True)
    energy_score = Column(Float, nullable=True)
    yield_score = Column(Float, nullable=True)
    e_factor = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    chemicals = relationship("Chemical", back_populates="analysis", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="analysis", cascade="all, delete-orphan")
    audit_trail = relationship("RecommendationAudit", back_populates="analysis", cascade="all, delete-orphan")
    feedbacks = relationship("ValidationFeedback", back_populates="analysis", cascade="all, delete-orphan")


class Chemical(Base):
    __tablename__ = "chemicals"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"))
    name = Column(String(255))
    formula = Column(String(100), nullable=True)
    cas_number = Column(String(50), nullable=True)
    smiles = Column(String(500), nullable=True)
    concentration = Column(String(50), nullable=True)
    toxicity_score = Column(Float, default=50.0)
    environmental_score = Column(Float, default=50.0)
    biodegradability_score = Column(Float, default=50.0)
    green_score = Column(Float, default=50.0)
    pubchem_cid = Column(Integer, nullable=True)
    risk_level = Column(String(20), default="medium")
    molecular_weight = Column(Float, nullable=True)
    log_p = Column(Float, nullable=True)
    h_bond_donors = Column(Integer, nullable=True)
    h_bond_acceptors = Column(Integer, nullable=True)
    rotatable_bonds = Column(Integer, nullable=True)
    deepchem_toxicity = Column(Float, nullable=True)
    deepchem_env_hazard = Column(Float, nullable=True)
    predicted_ld50 = Column(Float, nullable=True)

    analysis = relationship("Analysis", back_populates="chemicals")
    recommendations = relationship("Recommendation", back_populates="chemical", cascade="all, delete-orphan")


class Recommendation(Base):
    __tablename__ = "recommendations"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"))
    chemical_id = Column(Integer, ForeignKey("chemicals.id"))
    recommendation_type = Column(String(50), default="alternative")
    title = Column(String(255))
    description = Column(Text)
    scientific_explanation = Column(Text)
    source_chunk = Column(Text, nullable=True)
    confidence_score = Column(Float, default=0.5)
    uncertainty_level = Column(String(20), default="MEDIUM")
    limitations = Column(Text, nullable=True)
    scientific_source = Column(String(500), nullable=True)
    is_validated = Column(String(20), default="pending")
    validation_status = Column(String(20), default="PENDING")
    validation_message = Column(String(500), nullable=True)
    prompt_version = Column(String(50), default="1.0")

    analysis = relationship("Analysis", back_populates="recommendations")
    chemical = relationship("Chemical", back_populates="recommendations")


class RecommendationAudit(Base):
    __tablename__ = "recommendation_audit"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"))
    recommendation_id = Column(Integer, ForeignKey("recommendations.id"), nullable=True)
    step_name = Column(String(100))
    step_order = Column(Integer, default=0)
    input_data = Column(Text, nullable=True)
    output_data = Column(Text, nullable=True)
    confidence_at_step = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    analysis = relationship("Analysis", back_populates="audit_trail")


class ValidationFeedback(Base):
    __tablename__ = "validation_feedback"

    id = Column(Integer, primary_key=True, index=True)
    recommendation_id = Column(Integer, ForeignKey("recommendations.id"))
    analysis_id = Column(Integer, ForeignKey("analyses.id"))
    recommendation_text = Column(Text)
    human_decision = Column(String(50))
    edited_version = Column(Text, nullable=True)
    reviewer_comment = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    analysis = relationship("Analysis", back_populates="feedbacks")


class RecommendationHistory(Base):
    __tablename__ = "recommendation_history"

    id = Column(Integer, primary_key=True, index=True)
    recommendation_id = Column(Integer, ForeignKey("recommendations.id"))
    chemical_name = Column(String(255))
    recommendation_type = Column(String(50))
    was_approved = Column(Boolean, default=False)
    used_in_future = Column(Boolean, default=False)
    times_used = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class ScoringWeights(Base):
    __tablename__ = "scoring_weights"

    id = Column(Integer, primary_key=True, index=True)
    safety_weight = Column(Float, default=0.4)
    biodegradability_weight = Column(Float, default=0.3)
    environmental_weight = Column(Float, default=0.3)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255))
    document_type = Column(String(50), default="pdf")
    chunk_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"

    id = Column(Integer, primary_key=True, index=True)
    doc_id = Column(Integer, ForeignKey("knowledge_documents.id"))
    chunk_index = Column(Integer)
    content = Column(Text)
    embedding_id = Column(String(100), nullable=True)


class AnalysisReport(Base):
    __tablename__ = "analysis_reports"

    id = Column(Integer, primary_key=True, index=True)
    analysis_id = Column(Integer, ForeignKey("analyses.id"))
    report_path = Column(String(500))
    generated_at = Column(DateTime, default=datetime.datetime.utcnow)
