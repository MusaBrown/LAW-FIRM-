import os
import hashlib
import tempfile
from typing import Optional
from datetime import datetime
import threading

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.config import settings
from app.models.document import Document


class DocumentProcessor:
    """Service for processing uploaded documents."""
    
    def __init__(self):
        self.supported_types = {
            'application/pdf': self._process_pdf,
            'text/plain': self._process_text,
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document': self._process_docx,
            'application/msword': self._process_doc,
            'image/png': self._process_image,
            'image/jpeg': self._process_image,
            'image/tiff': self._process_image,
        }
    
    def process_document_async(self, document_id: int):
        """Process document in background thread."""
        thread = threading.Thread(
            target=self._process_document_worker,
            args=(document_id,)
        )
        thread.start()
    
    def _process_document_worker(self, document_id: int):
        """Worker function for background processing."""
        db = SessionLocal()
        try:
            document = db.query(Document).filter(Document.id == document_id).first()
            if document:
                self.process_document(document, db)
        finally:
            db.close()
    
    def process_document(self, document: Document, db: Session) -> bool:
        """Process a document and extract text."""
        try:
            document.processing_status = "processing"
            db.commit()
            
            # Get appropriate processor
            processor = self.supported_types.get(document.mime_type)
            
            if processor:
                text, metadata = processor(document.file_path)
            else:
                # Generic processing
                text = f"[Binary file: {document.original_filename}]"
                metadata = {"mime_type": document.mime_type}
            
            # Update document
            document.ocr_text_content = text
            document.extracted_metadata = metadata
            document.processing_status = "completed"
            
            # Generate embedding
            from app.ml.embeddings import EmbeddingService
            embedding_service = EmbeddingService()
            embedding_service.index_document(document, db)
            
            db.commit()
            return True
            
        except Exception as e:
            document.processing_status = "failed"
            document.processing_error = str(e)
            db.commit()
            return False
    
    def _process_pdf(self, file_path: str) -> tuple[str, dict]:
        """Process PDF file."""
        text = ""
        metadata = {}
        
        try:
            import pdfplumber
            
            with pdfplumber.open(file_path) as pdf:
                metadata["pages"] = len(pdf.pages)
                metadata["title"] = pdf.metadata.get("Title", "")
                metadata["author"] = pdf.metadata.get("Author", "")
                
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            # Fallback to PyPDF2
            try:
                import PyPDF2
                with open(file_path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    metadata["pages"] = len(reader.pages)
                    for page in reader.pages:
                        text += page.extract_text() or ""
            except Exception:
                pass
        
        # If still no text, try OCR
        if not text.strip():
            text = self._ocr_pdf(file_path)
            metadata["ocr_applied"] = True
        
        return text, metadata
    
    def _process_text(self, file_path: str) -> tuple[str, dict]:
        """Process plain text file."""
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            text = f.read()
        
        metadata = {"encoding": "utf-8", "chars": len(text)}
        return text, metadata
    
    def _process_docx(self, file_path: str) -> tuple[str, dict]:
        """Process Word document."""
        try:
            import docx
            doc = docx.Document(file_path)
            
            text = "\n".join([para.text for para in doc.paragraphs])
            
            metadata = {
                "paragraphs": len(doc.paragraphs),
                "tables": len(doc.tables),
            }
            
            # Try to get core properties
            try:
                core_props = doc.core_properties
                metadata["author"] = core_props.author
                metadata["created"] = str(core_props.created) if core_props.created else None
            except:
                pass
            
            return text, metadata
        except Exception as e:
            return f"[Error processing DOCX: {str(e)}]", {}
    
    def _process_doc(self, file_path: str) -> tuple[str, dict]:
        """Process older Word document (attempt conversion)."""
        # For .doc files, we would need antiword or conversion
        # Return placeholder for now
        return f"[Legacy Word document: requires manual conversion]", {"format": "doc"}
    
    def _process_image(self, file_path: str) -> tuple[str, dict]:
        """Process image with OCR."""
        text = self._ocr_image(file_path)
        metadata = {"ocr_applied": True}
        return text, metadata
    
    def _ocr_pdf(self, file_path: str) -> str:
        """OCR a PDF file."""
        try:
            from pdf2image import convert_from_path
            import pytesseract
            
            images = convert_from_path(file_path, dpi=200)
            text = ""
            
            for image in images:
                page_text = pytesseract.image_to_string(image)
                text += page_text + "\n"
            
            return text
        except Exception as e:
            return f"[OCR failed: {str(e)}]"
    
    def _ocr_image(self, file_path: str) -> str:
        """OCR an image file."""
        try:
            import pytesseract
            from PIL import Image
            
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            
            return text
        except Exception as e:
            return f"[OCR failed: {str(e)}]"
    
    def calculate_checksum(self, file_path: str) -> str:
        """Calculate SHA-256 checksum of a file."""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
