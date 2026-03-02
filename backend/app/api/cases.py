from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, or_
from typing import Optional, List
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models.case import Case, CaseStatus, CaseType, PriorityLevel
from app.models.client import Client
from app.models.user import User, UserRole
from app.models.case_event import CaseEvent, EventType
from app.schemas.case import (
    CaseCreate, 
    CaseResponse, 
    CaseUpdate, 
    CaseListResponse,
    CasePrediction,
)
from app.api.auth import get_current_user, require_role
from app.services.case_service import CaseService

router = APIRouter()


@router.get("", response_model=list[CaseListResponse])
def list_cases(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[CaseStatus] = None,
    case_type: Optional[CaseType] = None,
    priority: Optional[PriorityLevel] = None,
    search: Optional[str] = None,
    assigned_to_me: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List cases with filters."""
    query = db.query(
        Case.id,
        Case.case_number,
        Case.title,
        Case.case_type,
        Case.status,
        Case.priority_level,
        Case.client_id,
        Client.name.label("client_name"),
        Case.assigned_lawyer_id,
        User.first_name.label("lawyer_first_name"),
        User.last_name.label("lawyer_last_name"),
        Case.open_date,
        Case.risk_score,
        Case.win_probability,
    ).join(Client, Case.client_id == Client.id).outerjoin(
        User, Case.assigned_lawyer_id == User.id
    )
    
    # Apply filters
    if status:
        query = query.filter(Case.status == status)
    if case_type:
        query = query.filter(Case.case_type == case_type)
    if priority:
        query = query.filter(Case.priority_level == priority)
    if assigned_to_me and current_user.lawyer_profile:
        query = query.filter(Case.assigned_lawyer_id == current_user.lawyer_profile.id)
    if search:
        search_filter = or_(
            Case.title.ilike(f"%{search}%"),
            Case.case_number.ilike(f"%{search}%"),
            Case.description.ilike(f"%{search}%"),
            Client.name.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    # Order by priority and date
    query = query.order_by(
        func.case(
            (Case.priority_level == PriorityLevel.URGENT, 1),
            (Case.priority_level == PriorityLevel.HIGH, 2),
            (Case.priority_level == PriorityLevel.MEDIUM, 3),
            (Case.priority_level == PriorityLevel.LOW, 4),
            else_=5
        ),
        Case.open_date.desc()
    )
    
    results = query.offset(skip).limit(limit).all()
    
    # Format response
    cases = []
    for r in results:
        cases.append(CaseListResponse(
            id=r.id,
            case_number=r.case_number,
            title=r.title,
            case_type=r.case_type,
            status=r.status,
            priority_level=r.priority_level,
            client_id=r.client_id,
            client_name=r.client_name,
            assigned_lawyer_id=r.assigned_lawyer_id,
            assigned_lawyer_name=f"{r.lawyer_first_name} {r.lawyer_last_name}" if r.lawyer_first_name else None,
            open_date=r.open_date,
            risk_score=r.risk_score,
            win_probability=r.win_probability,
        ))
    
    return cases


@router.post("", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
def create_case(
    case_data: CaseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.PARTNER, UserRole.ASSOCIATE]))
):
    """Create a new case."""
    case_service = CaseService(db)
    case = case_service.create_case(case_data, current_user.id)
    return case


@router.get("/{case_id}", response_model=CaseResponse)
def get_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get case details."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    return case


@router.put("/{case_id}", response_model=CaseResponse)
def update_case(
    case_id: int,
    case_data: CaseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a case."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    # Update fields
    for field, value in case_data.dict(exclude_unset=True).items():
        setattr(case, field, value)
    
    # Handle case closure
    if case_data.status == CaseStatus.CLOSED and not case.close_date:
        case.close_date = datetime.utcnow()
    
    db.commit()
    db.refresh(case)
    return case


@router.delete("/{case_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.PARTNER]))
):
    """Delete a case (Admin/Partner only)."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    db.delete(case)
    db.commit()
    return None


@router.post("/{case_id}/analyze", response_model=CasePrediction)
def analyze_case(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Trigger ML analysis for a case."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    from app.ml.predictor import CaseOutcomePredictor
    predictor = CaseOutcomePredictor()
    
    prediction = predictor.predict(case, db)
    
    # Update case with predictions
    case.predicted_outcome = prediction["predicted_outcome"]
    case.win_probability = prediction["win_probability"]
    case.risk_score = prediction["risk_score"]
    case.prediction_confidence = prediction["confidence"]
    case.prediction_factors = prediction["key_factors"]
    
    db.commit()
    
    return CasePrediction(**prediction)


@router.get("/{case_id}/insights")
def get_case_insights(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get AI-generated insights for a case."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    insights = db.query(CaseEvent).filter(
        CaseEvent.case_id == case_id
    ).order_by(CaseEvent.event_date.desc()).all()
    
    return insights


@router.get("/{case_id}/timeline")
def get_case_timeline(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get case timeline with events."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    events = db.query(CaseEvent).filter(
        CaseEvent.case_id == case_id
    ).order_by(CaseEvent.event_date.asc()).all()
    
    return {
        "case_id": case_id,
        "case_number": case.case_number,
        "open_date": case.open_date,
        "close_date": case.close_date,
        "events": events,
    }


@router.post("/{case_id}/deadlines/auto-calculate")
def auto_calculate_deadlines(
    case_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Auto-calculate statutory deadlines based on case type."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Case not found"
        )
    
    deadlines = []
    
    # Calculate deadlines based on case type
    if case.case_type == CaseType.CIVIL:
        # Discovery deadline: 180 days from open
        discovery_deadline = case.open_date + timedelta(days=180)
        deadlines.append({
            "type": "discovery_deadline",
            "date": discovery_deadline,
            "description": "Discovery cutoff date"
        })
        
        # Motion deadline: 30 days before trial
        if case.expected_resolution_date:
            motion_deadline = case.expected_resolution_date - timedelta(days=30)
            deadlines.append({
                "type": "motion_deadline",
                "date": motion_deadline,
                "description": "Motion filing deadline"
            })
    
    elif case.case_type == CaseType.CRIMINAL:
        # Speedy trial: 180 days
        speedy_trial = case.open_date + timedelta(days=180)
        deadlines.append({
            "type": "speedy_trial",
            "date": speedy_trial,
            "description": "Speedy trial deadline"
        })
    
    # Create deadline events
    for deadline in deadlines:
        event = CaseEvent(
            case_id=case_id,
            event_type=EventType.COURT_DEADLINE,
            title=deadline["description"],
            description=f"Auto-calculated deadline: {deadline['type']}",
            event_date=deadline["date"],
            created_by=current_user.id,
        )
        db.add(event)
    
    db.commit()
    
    return {"deadlines": deadlines, "count": len(deadlines)}
