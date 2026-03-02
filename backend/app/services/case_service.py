from datetime import datetime
from sqlalchemy.orm import Session
from typing import Optional

from app.models.case import Case, CaseStatus
from app.models.lawyer import Lawyer
from app.schemas.case import CaseCreate


class CaseService:
    """Service for case business logic."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def generate_case_number(self) -> str:
        """Generate a unique case number."""
        # Format: CASE-YYYY-XXXXX
        year = datetime.utcnow().year
        
        # Get count of cases this year
        count = self.db.query(Case).filter(
            Case.case_number.like(f"CASE-{year}-%")
        ).count()
        
        return f"CASE-{year}-{count + 1:05d}"
    
    def create_case(self, case_data: CaseCreate, created_by: int) -> Case:
        """Create a new case."""
        # Generate case number
        case_number = self.generate_case_number()
        
        # Create case
        db_case = Case(
            case_number=case_number,
            title=case_data.title,
            description=case_data.description,
            case_type=case_data.case_type,
            status=case_data.status,
            priority_level=case_data.priority_level,
            client_id=case_data.client_id,
            assigned_lawyer_id=case_data.assigned_lawyer_id,
            court_jurisdiction=case_data.court_jurisdiction,
            judge_name=case_data.judge_name,
            financial_value=case_data.financial_value,
            contingency_percentage=case_data.contingency_percentage,
            statute_of_limitations=case_data.statute_of_limitations,
            opposing_party_name=case_data.opposing_party_name,
            opposing_counsel_name=case_data.opposing_counsel_name,
            opposing_counsel_firm=case_data.opposing_counsel_firm,
            tags=case_data.tags,
            custom_fields=case_data.custom_fields,
        )
        
        self.db.add(db_case)
        self.db.flush()  # Get the ID
        
        # Update lawyer case count
        if db_case.assigned_lawyer_id:
            lawyer = self.db.query(Lawyer).filter(
                Lawyer.id == db_case.assigned_lawyer_id
            ).first()
            if lawyer:
                lawyer.cases_active_count += 1
                lawyer.cases_total_count += 1
        
        self.db.commit()
        self.db.refresh(db_case)
        
        return db_case
    
    def reassign_case(self, case_id: int, new_lawyer_id: Optional[int]) -> Case:
        """Reassign a case to a different lawyer."""
        case = self.db.query(Case).filter(Case.id == case_id).first()
        if not case:
            raise ValueError("Case not found")
        
        old_lawyer_id = case.assigned_lawyer_id
        
        # Decrement old lawyer count
        if old_lawyer_id:
            old_lawyer = self.db.query(Lawyer).filter(
                Lawyer.id == old_lawyer_id
            ).first()
            if old_lawyer:
                old_lawyer.cases_active_count = max(0, old_lawyer.cases_active_count - 1)
        
        # Increment new lawyer count
        if new_lawyer_id:
            new_lawyer = self.db.query(Lawyer).filter(
                Lawyer.id == new_lawyer_id
            ).first()
            if new_lawyer:
                new_lawyer.cases_active_count += 1
        
        case.assigned_lawyer_id = new_lawyer_id
        self.db.commit()
        
        return case
    
    def close_case(self, case_id: int, outcome: CaseStatus) -> Case:
        """Close a case with an outcome."""
        case = self.db.query(Case).filter(Case.id == case_id).first()
        if not case:
            raise ValueError("Case not found")
        
        case.status = outcome
        case.close_date = datetime.utcnow()
        
        # Decrement lawyer active count
        if case.assigned_lawyer_id:
            lawyer = self.db.query(Lawyer).filter(
                Lawyer.id == case.assigned_lawyer_id
            ).first()
            if lawyer:
                lawyer.cases_active_count = max(0, lawyer.cases_active_count - 1)
        
        self.db.commit()
        return case
