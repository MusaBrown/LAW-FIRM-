from .user import UserCreate, UserResponse, UserLogin, Token, LawyerCreate, LawyerResponse
from .client import ClientCreate, ClientResponse, ClientUpdate
from .case import (
    CaseCreate, 
    CaseResponse, 
    CaseUpdate, 
    CaseListResponse,
    CaseAnalytics,
    CasePrediction,
)
from .document import DocumentCreate, DocumentResponse, DocumentUpload
from .case_event import CaseEventCreate, CaseEventResponse
from .ai_insight import AIInsightCreate, AIInsightResponse

__all__ = [
    "UserCreate",
    "UserResponse",
    "UserLogin",
    "Token",
    "LawyerCreate",
    "LawyerResponse",
    "ClientCreate",
    "ClientResponse",
    "ClientUpdate",
    "CaseCreate",
    "CaseResponse",
    "CaseUpdate",
    "CaseListResponse",
    "CaseAnalytics",
    "CasePrediction",
    "DocumentCreate",
    "DocumentResponse",
    "DocumentUpload",
    "CaseEventCreate",
    "CaseEventResponse",
    "AIInsightCreate",
    "AIInsightResponse",
]
