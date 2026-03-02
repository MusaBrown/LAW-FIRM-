from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from decimal import Decimal
from app.models.case import CaseType, CaseStatus, PriorityLevel


class CaseBase(BaseModel):
    title: str
    description: Optional[str] = None
    case_type: CaseType
    status: CaseStatus = CaseStatus.INTAKE
    priority_level: PriorityLevel = PriorityLevel.MEDIUM
    court_jurisdiction: Optional[str] = None
    judge_name: Optional[str] = None
    financial_value: Optional[Decimal] = None
    contingency_percentage: Optional[int] = None
    opposing_party_name: Optional[str] = None
    opposing_counsel_name: Optional[str] = None
    opposing_counsel_firm: Optional[str] = None


class CaseCreate(CaseBase):
    client_id: int
    assigned_lawyer_id: Optional[int] = None
    statute_of_limitations: Optional[datetime] = None
    tags: List[str] = []
    custom_fields: Dict[str, Any] = {}


class CaseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    case_type: Optional[CaseType] = None
    status: Optional[CaseStatus] = None
    priority_level: Optional[PriorityLevel] = None
    assigned_lawyer_id: Optional[int] = None
    court_jurisdiction: Optional[str] = None
    judge_name: Optional[str] = None
    financial_value: Optional[Decimal] = None
    close_date: Optional[datetime] = None
    opposing_party_name: Optional[str] = None
    opposing_counsel_name: Optional[str] = None
    tags: Optional[List[str]] = None


class CasePrediction(BaseModel):
    predicted_outcome: str
    win_probability: float = Field(..., ge=0, le=100)
    risk_score: int = Field(..., ge=0, le=100)
    predicted_resolution_days: Optional[int] = None
    confidence: float = Field(..., ge=0, le=1)
    key_factors: List[Dict[str, Any]]


class CaseResponse(CaseBase):
    id: int
    case_number: str
    client_id: int
    assigned_lawyer_id: Optional[int] = None
    open_date: datetime
    close_date: Optional[datetime] = None
    statute_of_limitations: Optional[datetime] = None
    expected_resolution_date: Optional[datetime] = None
    
    # AI Predictions
    predicted_outcome: Optional[str] = None
    win_probability: Optional[float] = None
    risk_score: Optional[int] = None
    predicted_resolution_days: Optional[int] = None
    prediction_confidence: Optional[float] = None
    
    # Financial
    total_billed: Decimal
    total_paid: Decimal
    
    # Metadata
    tags: List[str]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class CaseListResponse(BaseModel):
    id: int
    case_number: str
    title: str
    case_type: CaseType
    status: CaseStatus
    priority_level: PriorityLevel
    client_id: int
    client_name: str
    assigned_lawyer_id: Optional[int] = None
    assigned_lawyer_name: Optional[str] = None
    open_date: datetime
    risk_score: Optional[int] = None
    win_probability: Optional[float] = None


class CaseAnalytics(BaseModel):
    total_cases: int
    active_cases: int
    cases_by_type: Dict[str, int]
    cases_by_status: Dict[str, int]
    avg_case_duration_days: float
    total_financial_value: Decimal
    win_rate: float
    upcoming_deadlines: int
