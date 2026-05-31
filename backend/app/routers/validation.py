from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List
from app.database import get_db
from app.models import Analysis
from app.services.adaptive_learning import adaptive_learning

router = APIRouter(prefix="/api/validation", tags=["validation"])


class FeedbackSubmit(BaseModel):
    recommendation_id: int
    analysis_id: int
    recommendation_text: str
    human_decision: str
    edited_version: Optional[str] = None
    reviewer_comment: Optional[str] = None


@router.post("/submit")
def submit_feedback(body: FeedbackSubmit, db: Session = Depends(get_db)):
    if body.human_decision not in ("approved", "rejected"):
        raise HTTPException(status_code=400, detail="Decision must be 'approved' or 'rejected'")
    fb = adaptive_learning.store_feedback(
        db=db,
        recommendation_id=body.recommendation_id,
        analysis_id=body.analysis_id,
        recommendation_text=body.recommendation_text,
        human_decision=body.human_decision,
        edited_version=body.edited_version,
        reviewer_comment=body.reviewer_comment,
    )
    return {"status": "stored", "feedback_id": fb.id}


@router.get("/history")
def get_validation_history(db: Session = Depends(get_db)):
    return adaptive_learning.get_feedback_history(db)
