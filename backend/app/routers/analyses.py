import os
import shutil
import uuid
import json
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import Analysis, Chemical, Recommendation, AnalysisReport, RecommendationAudit
from app.schemas import AnalysisOut, AnalysisListItem, ValidationRequest, ScoreResponse
from app.services.pdf_extractor import PDFExtractor
from app.services.chem_extractor import ChemicalExtractor
from app.services.scoring_engine import ScoringEngine
from app.services.rag_engine import rag_engine
from app.services.llm_service import llm_service
from app.services.report_generator import ReportGenerator
from app.services.uncertainty_engine import uncertainty_engine
from app.services.recommendation_validator import recommendation_validator
from app.services.green_metrics import green_metrics
from app.services.adaptive_learning import adaptive_learning
from app.config import UPLOAD_DIR

router = APIRouter(prefix="/api/analyses", tags=["analyses"])


@router.post("/upload", response_model=AnalysisOut)
async def upload_analysis(
    file: UploadFile = File(...),
    title: str = Form("Untitled Analysis"),
    db: Session = Depends(get_db),
):
    ext = os.path.splitext(file.filename or "upload.pdf")[1] or ".pdf"
    unique_name = f"{uuid.uuid4()}{ext}"
    filepath = UPLOAD_DIR / unique_name

    with open(filepath, "wb") as f:
        shutil.copyfileobj(file.file, f)

    analysis = Analysis(title=title, pdf_filename=file.filename, status="extracting")
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    try:
        text = PDFExtractor.extract_text_safe(filepath)
        analysis.extracted_text = text
        analysis.status = "extracting_chemicals"
        db.commit()

        audit_entry("pdf_extraction", 1, {}, {"text_length": len(text)}, analysis.id, db)

        chemicals_data = ChemicalExtractor.extract(text)
        chemicals_data = await ChemicalExtractor.validate_with_pubchem(chemicals_data)

        audit_entry("chemical_extraction", 2, {"chemicals_found": len(chemicals_data)},
                     {"chemicals": [c["name"] for c in chemicals_data]}, analysis.id, db)

        weights = ScoringEngine.get_weights(db)
        scores_list = []
        for chem_data in chemicals_data:
            scores = ScoringEngine.calculate_scores(chem_data["name"], weights)
            metrics = green_metrics.calculate_all_metrics(chem_data["name"])

            chem = Chemical(
                analysis_id=analysis.id,
                name=chem_data["name"],
                formula=chem_data.get("formula"),
                cas_number=chem_data.get("cas"),
                smiles=chem_data.get("smiles"),
                concentration=chem_data.get("concentration"),
                pubchem_cid=chem_data.get("pubchem_cid"),
                molecular_weight=chem_data.get("molecular_weight"),
                log_p=chem_data.get("log_p"),
                **{k: v for k, v in scores.items() if k in ["toxicity_score", "environmental_score", "biodegradability_score", "green_score", "risk_level"]},
            )
            db.add(chem)
            scores_list.append({**chem_data, **scores, **metrics})
            db.commit()
            db.refresh(chem)

        analysis.overall_green_score = round(
            sum(s.get("green_score", 50) for s in scores_list) / len(scores_list), 2
        ) if scores_list else 50.0
        analysis.e_factor = round(sum(s.get("e_factor", 5) for s in scores_list) / len(scores_list), 2) if scores_list else 5.0
        analysis.docx_score = round(sum(s.get("safety_score", 50) for s in scores_list) / len(scores_list), 2) if scores_list else 50.0
        analysis.atom_economy = round(sum(s.get("atom_economy", 80) for s in scores_list) / len(scores_list), 2) if scores_list else 80.0
        analysis.waste_score = round(sum(s.get("waste_score", 50) for s in scores_list) / len(scores_list), 2) if scores_list else 50.0
        analysis.energy_score = round(sum(s.get("energy_score", 50) for s in scores_list) / len(scores_list), 2) if scores_list else 50.0
        analysis.yield_score = round(sum(s.get("yield_score", 85) for s in scores_list) / len(scores_list), 2) if scores_list else 85.0

        audit_entry("risk_scoring", 3, {"method": "scoring_engine", "weights": weights},
                     {"scores": scores_list}, analysis.id, db)

        analysis.status = "rag_query"
        db.commit()

        query_text = f"Green chemistry recommendations for: {', '.join(c['name'] for c in chemicals_data)}"
        rag_results = rag_engine.query(query_text)

        audit_entry("rag_retrieval", 4, {"query": query_text, "results_count": len(rag_results)},
                     {"chunks": [r["content"][:200] for r in rag_results]} if rag_results else {},
                     analysis.id, db)

        analysis.status = "generating_recommendations"
        db.commit()

        llm_recs = await llm_service.generate_recommendations(chemicals_data, rag_results)

        audit_entry("llm_response", 5, {"model": "deepseek/deepseek-chat", "prompt_version": "1.0"},
                     {"recommendations": llm_recs}, analysis.id, db)

        for i, rec in enumerate(llm_recs):
            chem_name = rec.get("chemical_name", "")
            chem = db.query(Chemical).filter(
                Chemical.analysis_id == analysis.id,
                Chemical.name == chem_name,
            ).first()

            confidence_str = rec.get("confidence", "MEDIUM")
            confidence_map = {"HIGH": 0.9, "MEDIUM": 0.6, "LOW": 0.3}
            confidence_score = confidence_map.get(confidence_str, 0.6)

            ue = uncertainty_engine.calculate_uncertainty(confidence_score, rec.get("recommendation_type", "alternative"))

            chem_scores = {}
            if chem:
                chem_scores = {
                    "toxicity_score": chem.toxicity_score,
                    "environmental_score": chem.environmental_score,
                    "biodegradability_score": chem.biodegradability_score,
                    "green_score": chem.green_score,
                    "name": chem.name,
                }

            val = recommendation_validator.validate(rec, chem_scores)

            recommendation = Recommendation(
                analysis_id=analysis.id,
                chemical_id=chem.id if chem else None,
                recommendation_type=rec.get("recommendation_type", "alternative"),
                title=rec.get("alternative", "Green Chemistry Recommendation"),
                description=rec.get("explanation", ""),
                scientific_explanation=rec.get("explanation", ""),
                source_chunk=rag_results[0]["content"] if rag_results else None,
                confidence_score=confidence_score,
                uncertainty_level=ue["uncertainty_level"],
                limitations=json.dumps(ue["limitations"]),
                scientific_source=rec.get("source", "Green Chemistry Literature"),
                validation_status=val["validation_status"],
                validation_message=val["validation_message"],
                prompt_version="1.0",
            )
            db.add(recommendation)

        scores = [s.get("green_score", 50) for s in scores_list]
        analysis.overall_green_score = round(sum(scores) / len(scores), 2) if scores else 50.0
        analysis.status = "awaiting_validation"
        db.commit()

        audit_entry("recommendation_generated", 6, {"count": len(llm_recs)},
                     {"summary": [r.get("alternative", "") for r in llm_recs]},
                     analysis.id, db)

    except Exception as e:
        analysis.status = "error"
        db.commit()
        raise HTTPException(status_code=500, detail=str(e))

    db.refresh(analysis)
    return analysis


@router.get("/", response_model=List[AnalysisListItem])
def list_analyses(db: Session = Depends(get_db)):
    analyses = db.query(Analysis).order_by(Analysis.created_at.desc()).all()
    return analyses


@router.get("/{analysis_id}", response_model=AnalysisOut)
def get_analysis(analysis_id: int, db: Session = Depends(get_db)):
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return analysis


@router.put("/{analysis_id}/validate", response_model=AnalysisOut)
def validate_analysis(
    analysis_id: int,
    body: ValidationRequest,
    db: Session = Depends(get_db),
):
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    if body.decision not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="Decision must be 'approved' or 'rejected'")

    analysis.human_decision = body.decision
    analysis.decision_notes = body.notes
    analysis.status = "validated"

    for rec in analysis.recommendations:
        rec.is_validated = body.decision
        adaptive_learning.store_feedback(
            db=db,
            recommendation_id=rec.id,
            analysis_id=analysis_id,
            recommendation_text=rec.title,
            human_decision=body.decision,
            reviewer_comment=body.notes,
        )

    audit_entry("human_validation", 7, {"decision": body.decision, "notes": body.notes},
                 {"status": "completed"}, analysis.id, db)

    db.commit()
    db.refresh(analysis)
    return analysis


@router.post("/{analysis_id}/generate-report")
def generate_report(analysis_id: int, db: Session = Depends(get_db)):
    analysis = db.query(Analysis).filter(Analysis.id == analysis_id).first()
    if not analysis:
        raise HTTPException(status_code=404, detail="Analysis not found")

    chemicals = [
        {
            "name": c.name,
            "formula": c.formula,
            "risk_level": c.risk_level,
            "green_score": c.green_score,
            "toxicity_score": c.toxicity_score,
            "environmental_score": c.environmental_score,
            "biodegradability_score": c.biodegradability_score,
            "concentration": c.concentration,
            "molecular_weight": c.molecular_weight,
            "log_p": c.log_p,
        }
        for c in analysis.chemicals
    ]
    recommendations = [
        {
            "title": r.title,
            "recommendation_type": r.recommendation_type,
            "alternative": r.title,
            "chemical_name": r.chemical.name if r.chemical else "General",
            "explanation": r.scientific_explanation,
            "scientific_explanation": r.scientific_explanation,
            "source": r.scientific_source,
            "scientific_source": r.scientific_source,
            "confidence_score": r.confidence_score,
            "confidence": "HIGH" if r.confidence_score >= 0.8 else "MEDIUM" if r.confidence_score >= 0.5 else "LOW",
            "uncertainty_level": r.uncertainty_level,
            "limitations": r.limitations,
            "validation_status": r.validation_status,
            "source_chunk": r.source_chunk,
        }
        for r in analysis.recommendations
    ]

    audit_entries = [
        {
            "step_name": a.step_name,
            "step_order": a.step_order,
            "input_data": a.input_data,
            "output_data": a.output_data,
            "confidence_at_step": a.confidence_at_step,
            "created_at": a.created_at.isoformat() if a.created_at else "",
        }
        for a in analysis.audit_trail
    ]

    report_path = ReportGenerator.generate_report(
        analysis_title=analysis.title,
        chemicals=chemicals,
        recommendations=recommendations,
        overall_score=analysis.overall_green_score or 50.0,
        human_decision=analysis.human_decision,
        timestamp=analysis.created_at.strftime("%Y-%m-%d %H:%M UTC"),
        decision_trace=audit_entries,
        advanced_metrics={
            "e_factor": analysis.e_factor,
            "atom_economy": analysis.atom_economy,
            "waste_score": analysis.waste_score,
            "energy_score": analysis.energy_score,
            "yield_score": analysis.yield_score,
        },
        human_notes=analysis.decision_notes,
    )

    report = AnalysisReport(analysis_id=analysis.id, report_path=report_path)
    db.add(report)
    db.commit()

    return {"report_path": report_path, "download_url": f"/api/reports/{os.path.basename(report_path)}"}


def audit_entry(step_name: str, step_order: int, input_data: dict, output_data: dict, analysis_id: int, db: Session):
    entry = RecommendationAudit(
        analysis_id=analysis_id,
        step_name=step_name,
        step_order=step_order,
        input_data=json.dumps(input_data),
        output_data=json.dumps(output_data),
    )
    db.add(entry)
    db.commit()
