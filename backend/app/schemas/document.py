from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime
from app.models.document import DocumentType


class DocumentBase(BaseModel):
    doc_type: DocumentType = DocumentType.OTHER
    doc_category: Optional[str] = None
    is_confidential: bool = False
    access_level: str = "all"


class DocumentCreate(DocumentBase):
    case_id: int
    filename: str
    original_filename: str
    file_path: str
    file_size: int
    mime_type: str
    checksum: str
    uploaded_by: int


class DocumentUpload(BaseModel):
    case_id: int
    doc_type: DocumentType = DocumentType.OTHER
    is_confidential: bool = False


class DocumentResponse(DocumentBase):
    id: int
    case_id: int
    filename: str
    original_filename: str
    file_size: int
    mime_type: str
    processing_status: str
    ocr_text_content: Optional[str] = None
    extracted_metadata: Dict[str, Any]
    version_number: int
    is_latest_version: bool
    uploaded_by: int
    upload_date: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True
