from typing import Dict, List, Optional
from datetime import datetime
from sqlalchemy.orm import Session
from app.models import ValidationFeedback, RecommendationHistory, Recommendation


class AdaptiveLearning:
    @staticmethod
    def store_feedback(
        db: Session,
        recommendation_id: int,
        analysis_id: int,
        recommendation_text: str,
        human_decision: str,
        edited_version: Optional[str] = None,
        reviewer_comment: Optional[str] = None,
    ) -> ValidationFeedback:
        fb = ValidationFeedback(
            recommendation_id=recommendation_id,
            analysis_id=analysis_id,
            recommendation_text=recommendation_text,
            human_decision=human_decision,
            edited_version=edited_version,
            reviewer_comment=reviewer_comment,
            timestamp=datetime.utcnow(),
        )
        db.add(fb)

        hist = RecommendationHistory(
            recommendation_id=recommendation_id,
            chemical_name="",
            recommendation_type="",
            was_approved=(human_decision == "approved"),
        )
        if human_decision == "approved":
            rec = db.query(Recommendation).filter(Recommendation.id == recommendation_id).first()
            if rec:
                hist.chemical_name = rec.chemical.name if rec.chemical else ""
                hist.recommendation_type = rec.recommendation_type

        db.add(hist)
        db.commit()
        db.refresh(fb)
        return fb

    @staticmethod
    def get_feedback_history(db: Session, limit: int = 50) -> List[Dict]:
        feedbacks = (
            db.query(ValidationFeedback)
            .order_by(ValidationFeedback.timestamp.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "id": f.id,
                "recommendation_id": f.recommendation_id,
                "human_decision": f.human_decision,
                "edited_version": f.edited_version,
                "reviewer_comment": f.reviewer_comment,
                "timestamp": f.timestamp.isoformat(),
            }
            for f in feedbacks
        ]

    @staticmethod
    def get_analytics(db: Session) -> Dict:
        total_feedback = db.query(ValidationFeedback).count()
        approved = db.query(ValidationFeedback).filter(
            ValidationFeedback.human_decision == "approved"
        ).count()
        rejected = db.query(ValidationFeedback).filter(
            ValidationFeedback.human_decision == "rejected"
        ).count()
        edited = db.query(ValidationFeedback).filter(
            ValidationFeedback.edited_version.isnot(None)
        ).count()

        approval_rate = round((approved / total_feedback * 100), 1) if total_feedback > 0 else 0
        rejection_rate = round((rejected / total_feedback * 100), 1) if total_feedback > 0 else 0

        return {
            "total_feedback": total_feedback,
            "approved": approved,
            "rejected": rejected,
            "edited": edited,
            "approval_rate": approval_rate,
            "rejection_rate": rejection_rate,
        }


adaptive_learning = AdaptiveLearning()
