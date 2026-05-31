from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Analysis, Chemical, ValidationFeedback
from app.services.adaptive_learning import adaptive_learning
from app.services.scoring_engine import ScoringEngine
from sqlalchemy import func
from datetime import datetime, timedelta

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/feedback")
def feedback_analytics(db: Session = Depends(get_db)):
    return adaptive_learning.get_analytics(db)


@router.get("/historical")
def historical_analytics(db: Session = Depends(get_db)):
    total = db.query(Analysis).count()
    validated = db.query(Analysis).filter(Analysis.status == "validated").count()
    avg_score = db.query(func.avg(Analysis.overall_green_score)).scalar() or 0

    top_chemicals = (
        db.query(Chemical.name, func.count(Chemical.id).label("count"))
        .group_by(Chemical.name)
        .order_by(func.count(Chemical.id).desc())
        .limit(10)
        .all()
    )

    now = datetime.utcnow()
    monthly = []
    for i in range(6):
        month_start = now - timedelta(days=30 * i)
        month_end = now - timedelta(days=30 * (i + 1))
        count = (
            db.query(Analysis)
            .filter(Analysis.created_at <= month_start, Analysis.created_at >= month_end)
            .count()
        )
        monthly.append({
            "period": month_start.strftime("%Y-%m"),
            "count": count,
        })

    feedback = db.query(ValidationFeedback).count()
    approved = db.query(ValidationFeedback).filter(
        ValidationFeedback.human_decision == "approved"
    ).count()
    rejection_rate = round(
        ((feedback - approved) / feedback * 100), 1
    ) if feedback > 0 else 0

    return {
        "total_analyses": total,
        "validated_count": validated,
        "average_green_score": round(float(avg_score), 1),
        "most_common_chemicals": [
            {"name": c.name, "count": c.count} for c in top_chemicals
        ],
        "approval_rate": round((approved / feedback * 100), 1) if feedback > 0 else 0,
        "rejection_rate": rejection_rate,
        "monthly_trends": monthly,
        "total_feedback_entries": feedback,
    }


@router.get("/weights")
def get_scoring_weights(db: Session = Depends(get_db)):
    return ScoringEngine.get_weights(db)


@router.get("/chemical-summary")
def chemical_summary(db: Session = Depends(get_db)):
    chems = db.query(Chemical).all()
    total = len(chems)
    if total == 0:
        return {"total_chemicals": 0, "avg_toxicity": 0, "avg_env": 0, "avg_bio": 0, "avg_green": 0}
    return {
        "total_chemicals": total,
        "avg_toxicity": round(sum(c.toxicity_score for c in chems) / total, 1),
        "avg_environmental": round(sum(c.environmental_score for c in chems) / total, 1),
        "avg_biodegradability": round(sum(c.biodegradability_score for c in chems) / total, 1),
        "avg_green_score": round(sum(c.green_score for c in chems) / total, 1),
        "high_risk_count": sum(1 for c in chems if c.risk_level == "high"),
        "medium_risk_count": sum(1 for c in chems if c.risk_level == "medium"),
        "low_risk_count": sum(1 for c in chems if c.risk_level == "low"),
    }
