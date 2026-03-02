from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class AIInsightBase(BaseModel):
    insight_type: str
    title: str
    summary: Optional[str] = None


class AIInsightCreate(AIInsightBase):
    case_id: int
    generated_report_json: Dict[str, Any]
    raw_content: Optional[str] = None
    model_version: str
    model_provider: Optional[str] = None
    confidence_score: Optional[float] = None


class AIInsightResponse(AIInsightBase):
    id: int
    case_id: int
    generated_report_json: Dict[str, Any]
    model_version: str
    model_provider: Optional[str] = None
    confidence_score: Optional[float] = None
    reliability_rating: Optional[str] = None
    review_status: str
    reviewer_notes: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    was_useful: Optional[bool] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
