from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.client import ClientType


class ClientBase(BaseModel):
    name: str
    client_type: ClientType = ClientType.INDIVIDUAL
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: str = "USA"
    company_name: Optional[str] = None
    notes: Optional[str] = None


class ClientCreate(ClientBase):
    tax_id: Optional[str] = None
    custom_fields: Dict[str, Any] = {}


class ClientUpdate(BaseModel):
    name: Optional[str] = None
    client_type: Optional[ClientType] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None
    company_name: Optional[str] = None
    notes: Optional[str] = None
    custom_fields: Optional[Dict[str, Any]] = None


class ClientResponse(ClientBase):
    id: int
    conflict_check_status: str
    conflict_check_date: Optional[datetime] = None
    engagement_letter_signed: bool
    engagement_letter_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
