from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, extract
from typing import Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.models.case import Case, CaseStatus, CaseType
from app.models.user import Lawyer
from app.models.user import User, UserRole
from app.api.auth import get_current_user, require_role

router = APIRouter()


@router.get("/dashboard")
def get_dashboard_analytics(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get dashboard analytics."""
    today = datetime.utcnow()
    thirty_days_ago = today - timedelta(days=30)
    
    # Case counts
    total_cases = db.query(Case).count()
    active_cases = db.query(Case).filter(
        Case.status.notin_([CaseStatus.CLOSED, CaseStatus.ARCHIVED, CaseStatus.DISMISSED])
    ).count()
    
    # Cases by type
    cases_by_type = db.query(
        Case.case_type,
        func.count(Case.id).label("count")
    ).group_by(Case.case_type).all()
    
    # Cases by status
    cases_by_status = db.query(
        Case.status,
        func.count(Case.id).label("count")
    ).group_by(Case.status).all()
    
    # Recent cases
    recent_cases = db.query(Case).filter(
        Case.created_at >= thirty_days_ago
    ).count()
    
    # Win rate calculation
    decided_cases = db.query(Case).filter(
        Case.status.in_([CaseStatus.WON, CaseStatus.LOST])
    ).count()
    won_cases = db.query(Case).filter(Case.status == CaseStatus.WON).count()
    win_rate = (won_cases / decided_cases * 100) if decided_cases > 0 else 0
    
    # Financial metrics
    total_value = db.query(func.sum(Case.financial_value)).scalar() or 0
    total_billed = db.query(func.sum(Case.total_billed)).scalar() or 0
    total_paid = db.query(func.sum(Case.total_paid)).scalar() or 0
    
    # Upcoming deadlines
    from app.models.case_event import CaseEvent
    upcoming_deadlines = db.query(CaseEvent).filter(
        CaseEvent.event_date >= today,
        CaseEvent.event_date <= today + timedelta(days=30)
    ).count()
    
    return {
        "overview": {
            "total_cases": total_cases,
            "active_cases": active_cases,
            "recent_cases_30d": recent_cases,
            "win_rate": round(win_rate, 2),
            "upcoming_deadlines": upcoming_deadlines,
        },
        "financial": {
            "total_case_value": float(total_value),
            "total_billed": float(total_billed),
            "total_paid": float(total_paid),
            "outstanding": float(total_billed - total_paid),
        },
        "distribution": {
            "by_type": {ct.value: count for ct, count in cases_by_type},
            "by_status": {st.value: count for st, count in cases_by_status},
        }
    }


@router.get("/caseload")
def get_caseload_analytics(
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get caseload trends over time."""
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        start_date = end_date - timedelta(days=365)
    
    # Monthly case intake
    monthly_data = db.query(
        extract('year', Case.open_date).label('year'),
        extract('month', Case.open_date).label('month'),
        func.count(Case.id).label('count')
    ).filter(
        Case.open_date >= start_date,
        Case.open_date <= end_date
    ).group_by('year', 'month').order_by('year', 'month').all()
    
    return {
        "period": {
            "start": start_date,
            "end": end_date
        },
        "monthly_intake": [
            {
                "year": int(row.year),
                "month": int(row.month),
                "count": row.count
            }
            for row in monthly_data
        ]
    }


@router.get("/win-rates")
def get_win_rate_analytics(
    db: Session = Depends(get_db),
    current_user = Depends(require_role([UserRole.ADMIN, UserRole.PARTNER]))
):
    """Get win rates by lawyer and case type."""
    # Win rate by lawyer
    lawyer_stats = db.query(
        Lawyer.id,
        User.first_name,
        User.last_name,
        func.count(Case.id).label("total_cases"),
        func.sum(func.case((Case.status == CaseStatus.WON, 1), else_=0)).label("won_cases"),
        func.sum(func.case((Case.status == CaseStatus.LOST, 1), else_=0)).label("lost_cases")
    ).join(User, Lawyer.user_id == User.id).outerjoin(
        Case, Lawyer.id == Case.assigned_lawyer_id
    ).group_by(Lawyer.id, User.first_name, User.last_name).all()
    
    lawyer_win_rates = []
    for stat in lawyer_stats:
        decided = stat.won_cases + stat.lost_cases
        win_rate = (stat.won_cases / decided * 100) if decided > 0 else 0
        lawyer_win_rates.append({
            "lawyer_id": stat.id,
            "lawyer_name": f"{stat.first_name} {stat.last_name}",
            "total_cases": stat.total_cases or 0,
            "decided_cases": decided,
            "won_cases": stat.won_cases or 0,
            "win_rate": round(win_rate, 2)
        })
    
    # Win rate by case type
    type_stats = db.query(
        Case.case_type,
        func.count(Case.id).label("total"),
        func.sum(func.case((Case.status == CaseStatus.WON, 1), else_=0)).label("won"),
    ).group_by(Case.case_type).all()
    
    type_win_rates = []
    for stat in type_stats:
        decided = (stat.won or 0) + db.query(func.count(Case.id)).filter(
            Case.case_type == stat.case_type,
            Case.status == CaseStatus.LOST
        ).scalar()
        win_rate = (stat.won / decided * 100) if decided > 0 else 0
        type_win_rates.append({
            "case_type": stat.case_type.value,
            "total_cases": stat.total,
            "won_cases": stat.won or 0,
            "win_rate": round(win_rate, 2)
        })
    
    return {
        "by_lawyer": lawyer_win_rates,
        "by_case_type": type_win_rates
    }


@router.get("/financial")
def get_financial_analytics(
    db: Session = Depends(get_db),
    current_user = Depends(require_role([UserRole.ADMIN, UserRole.PARTNER]))
):
    """Get financial analytics and forecasting."""
    # Revenue by practice area
    revenue_by_type = db.query(
        Case.case_type,
        func.sum(Case.total_billed).label("billed"),
        func.sum(Case.total_paid).label("paid")
    ).group_by(Case.case_type).all()
    
    # Active case values
    active_case_values = db.query(
        func.sum(Case.financial_value).label("total_value"),
        func.avg(Case.financial_value).label("avg_value"),
        func.count(Case.id).label("count")
    ).filter(
        Case.status.notin_([CaseStatus.CLOSED, CaseStatus.ARCHIVED, CaseStatus.DISMISSED])
    ).first()
    
    # Monthly billing trend
    from app.models.case_event import CaseEvent
    monthly_billing = db.query(
        extract('year', CaseEvent.event_date).label('year'),
        extract('month', CaseEvent.event_date).label('month'),
        func.sum(CaseEvent.billable_amount).label('amount')
    ).filter(
        CaseEvent.billable_amount.isnot(None)
    ).group_by('year', 'month').order_by('year', 'month').limit(12).all()
    
    return {
        "by_practice_area": [
            {
                "case_type": row.case_type.value,
                "billed": float(row.billed or 0),
                "paid": float(row.paid or 0),
                "outstanding": float((row.billed or 0) - (row.paid or 0))
            }
            for row in revenue_by_type
        ],
        "active_cases": {
            "count": active_case_values.count or 0,
            "total_value": float(active_case_values.total_value or 0),
            "average_value": float(active_case_values.avg_value or 0)
        },
        "monthly_billing": [
            {
                "year": int(row.year),
                "month": int(row.month),
                "amount": float(row.amount or 0)
            }
            for row in monthly_billing
        ]
    }


@router.get("/lawyer-performance/{lawyer_id}")
def get_lawyer_performance(
    lawyer_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(require_role([UserRole.ADMIN, UserRole.PARTNER]))
):
    """Get detailed performance metrics for a lawyer."""
    lawyer = db.query(Lawyer).filter(Lawyer.id == lawyer_id).first()
    if not lawyer:
        raise HTTPException(status_code=404, detail="Lawyer not found")
    
    # Case metrics
    case_metrics = db.query(
        func.count(Case.id).label("total"),
        func.sum(func.case((Case.status.notin_([CaseStatus.CLOSED, CaseStatus.ARCHIVED]), 1), else_=0)).label("active"),
        func.sum(func.case((Case.status == CaseStatus.WON, 1), else_=0)).label("won"),
        func.sum(func.case((Case.status == CaseStatus.LOST, 1), else_=0)).label("lost"),
    ).filter(Case.assigned_lawyer_id == lawyer_id).first()
    
    # Cases by type
    cases_by_type = db.query(
        Case.case_type,
        func.count(Case.id).label("count")
    ).filter(Case.assigned_lawyer_id == lawyer_id).group_by(Case.case_type).all()
    
    # Recent activity
    recent_cases = db.query(Case).filter(
        Case.assigned_lawyer_id == lawyer_id
    ).order_by(Case.created_at.desc()).limit(5).all()
    
    decided = (case_metrics.won or 0) + (case_metrics.lost or 0)
    win_rate = (case_metrics.won / decided * 100) if decided > 0 else 0
    
    return {
        "lawyer_id": lawyer_id,
        "lawyer_name": lawyer.user.full_name if lawyer.user else None,
        "metrics": {
            "total_cases": case_metrics.total or 0,
            "active_cases": case_metrics.active or 0,
            "won_cases": case_metrics.won or 0,
            "lost_cases": case_metrics.lost or 0,
            "win_rate": round(win_rate, 2)
        },
        "cases_by_type": {ct.value: count for ct, count in cases_by_type},
        "recent_cases": [
            {
                "id": c.id,
                "case_number": c.case_number,
                "title": c.title,
                "status": c.status.value
            }
            for c in recent_cases
        ]
    }
