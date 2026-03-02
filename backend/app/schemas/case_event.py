from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal
from app.models.case_event import EventType


class CaseEventBase(BaseModel):
    event_type: EventType
    title: str
    description: Optional[str] = None
    event_date: datetime
    event_end_date: Optional[datetime] = None
    all_day: bool = False
    location: Optional[str] = None
    virtual_link: Optional[str] = None


class CaseEventCreate(CaseEventBase):
    case_id: int
    billable_hours: Optional[Decimal] = None
    billable_amount: Optional[Decimal] = None


class CaseEventResponse(CaseEventBase):
    id: int
    case_id: int
    outcome: Optional[str] = None
    outcome_notes: Optional[str] = None
    reminder_sent: bool
    billable_hours: Optional[Decimal] = None
    billable_amount: Optional[Decimal] = None
    created_by: int
    created_at: datetime
    
    class Config:
        from_attributes = True
