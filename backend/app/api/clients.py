from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from typing import Optional

from app.core.database import get_db
from app.models.client import Client, ClientType
from app.models.case import Case
from app.models.user import UserRole
from app.schemas.client import ClientCreate, ClientResponse, ClientUpdate
from app.api.auth import get_current_user, require_role

router = APIRouter()


@router.get("", response_model=list[ClientResponse])
def list_clients(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    client_type: Optional[ClientType] = None,
    search: Optional[str] = None,
    conflict_status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List clients with filters."""
    query = db.query(Client)
    
    if client_type:
        query = query.filter(Client.client_type == client_type)
    
    if conflict_status:
        query = query.filter(Client.conflict_check_status == conflict_status)
    
    if search:
        search_filter = or_(
            Client.name.ilike(f"%{search}%"),
            Client.email.ilike(f"%{search}%"),
            Client.company_name.ilike(f"%{search}%"),
            Client.phone.ilike(f"%{search}%")
        )
        query = query.filter(search_filter)
    
    clients = query.order_by(Client.name).offset(skip).limit(limit).all()
    return clients


@router.post("", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(
    client_data: ClientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Create a new client."""
    # Check for conflicts
    existing = db.query(Client).filter(
        or_(
            Client.name.ilike(f"%{client_data.name}%"),
            Client.email == client_data.email if client_data.email else False
        )
    ).first()
    
    db_client = Client(**client_data.dict())
    db.add(db_client)
    db.commit()
    db.refresh(db_client)
    return db_client


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(
    client_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get client details."""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    return client


@router.put("/{client_id}", response_model=ClientResponse)
def update_client(
    client_id: int,
    client_data: ClientUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update a client."""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    for field, value in client_data.dict(exclude_unset=True).items():
        setattr(client, field, value)
    
    db.commit()
    db.refresh(client)
    return client


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(
    client_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role([UserRole.ADMIN, UserRole.PARTNER]))
):
    """Delete a client (Admin/Partner only)."""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    # Check for active cases
    active_cases = db.query(Case).filter(
        Case.client_id == client_id,
        Case.status.notin_(["closed", "archived"])
    ).count()
    
    if active_cases > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete client with {active_cases} active cases"
        )
    
    db.delete(client)
    db.commit()
    return None


@router.post("/{client_id}/conflict-check")
def run_conflict_check(
    client_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Run conflict check for a client."""
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    # Find potential conflicts
    conflicts = []
    
    # Check for similar names
    similar_clients = db.query(Client).filter(
        Client.id != client_id,
        or_(
            Client.name.ilike(f"%{client.name}%"),
            client.name.ilike(f"%{Client.name}%")
        )
    ).all()
    
    for similar in similar_clients:
        conflicts.append({
            "type": "similar_name",
            "entity": "client",
            "name": similar.name,
            "id": similar.id,
            "risk": "medium"
        })
    
    # Check opposing parties in cases
    opposing_parties = db.query(Case).filter(
        Case.opposing_party_name.ilike(f"%{client.name}%")
    ).all()
    
    for case in opposing_parties:
        conflicts.append({
            "type": "opposing_party",
            "entity": "case",
            "case_number": case.case_number,
            "case_id": case.id,
            "opposing_party": case.opposing_party_name,
            "risk": "high"
        })
    
    # Update conflict check status
    client.conflict_check_status = "cleared" if not conflicts else "flagged"
    client.conflict_check_date = datetime.utcnow()
    db.commit()
    
    return {
        "client_id": client_id,
        "status": client.conflict_check_status,
        "conflicts_found": len(conflicts),
        "conflicts": conflicts
    }
from datetime import datetime
