import numpy as np
from typing import List, Dict, Any, Optional
import json
from sentence_transformers import SentenceTransformer

from app.core.config import settings
from app.models.document import Document
from app.models.legal_precedent import LegalPrecedent
from sqlalchemy.orm import Session


class EmbeddingService:
    """Service for generating and searching embeddings."""
    
    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or settings.EMBEDDING_MODEL
        self.model = None
        self._load_model()
        
        # In-memory index for development (use FAISS/ChromaDB in production)
        self.document_index: Dict[int, np.ndarray] = {}
        self.precedent_index: Dict[int, np.ndarray] = {}
    
    def _load_model(self):
        """Load the sentence transformer model."""
        try:
            self.model = SentenceTransformer(self.model_name)
        except Exception as e:
            print(f"Error loading embedding model: {e}")
            # Fallback to simpler model
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """Generate embedding for text."""
        if not text:
            text = ""
        
        # Truncate long texts
        max_chars = 10000
        if len(text) > max_chars:
            text = text[:max_chars]
        
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding
    
    def index_document(self, document: Document, db: Session) -> bool:
        """Index a document for semantic search."""
        if not document.ocr_text_content:
            return False
        
        try:
            embedding = self.generate_embedding(document.ocr_text_content)
            
            # Store in database
            document.embedding_vector = embedding.tolist()
            db.commit()
            
            # Update in-memory index
            self.document_index[document.id] = embedding
            
            return True
        except Exception as e:
            print(f"Error indexing document {document.id}: {e}")
            return False
    
    def index_precedent(self, precedent: LegalPrecedent, db: Session) -> bool:
        """Index a legal precedent for semantic search."""
        text = f"{precedent.case_name}. {precedent.summary}"
        if precedent.holding:
            text += f" Holding: {precedent.holding}"
        
        try:
            embedding = self.generate_embedding(text)
            
            precedent.embedding_vector = embedding.tolist()
            db.commit()
            
            self.precedent_index[precedent.id] = embedding
            
            return True
        except Exception as e:
            print(f"Error indexing precedent {precedent.id}: {e}")
            return False
    
    def search_documents(
        self, 
        query: str, 
        case_id: Optional[int] = None,
        limit: int = 10,
        db: Session = None
    ) -> List[Dict[str, Any]]:
        """Semantic search across documents."""
        if not db:
            return []
        
        # Generate query embedding
        query_embedding = self.generate_embedding(query)
        
        # Get candidate documents
        doc_query = db.query(Document).filter(
            Document.processing_status == "completed",
            Document.embedding_vector.isnot(None)
        )
        
        if case_id:
            doc_query = doc_query.filter(Document.case_id == case_id)
        
        documents = doc_query.all()
        
        # Calculate similarities
        results = []
        for doc in documents:
            if doc.embedding_vector:
                doc_embedding = np.array(doc.embedding_vector)
                similarity = self._cosine_similarity(query_embedding, doc_embedding)
                
                results.append({
                    "id": doc.id,
                    "case_id": doc.case_id,
                    "filename": doc.original_filename,
                    "doc_type": doc.doc_type.value,
                    "text": doc.ocr_text_content[:500] if doc.ocr_text_content else None,
                    "similarity": round(float(similarity), 4)
                })
        
        # Sort by similarity
        results.sort(key=lambda x: x["similarity"], reverse=True)
        
        return results[:limit]
    
    def search_precedents(
        self, 
        query: str, 
        practice_area: Optional[str] = None,
        jurisdiction: Optional[str] = None,
        limit: int = 5,
        db: Session = None
    ) -> List[Dict[str, Any]]:
        """Search legal precedents."""
        if not db:
            return []
        
        query_embedding = self.generate_embedding(query)
        
        # Get candidate precedents
        prec_query = db.query(LegalPrecedent).filter(
            LegalPrecedent.embedding_vector.isnot(None)
        )
        
        if practice_area:
            prec_query = prec_query.filter(
                LegalPrecedent.practice_area == practice_area
            )
        if jurisdiction:
            prec_query = prec_query.filter(
                LegalPrecedent.jurisdiction.ilike(f"%{jurisdiction}%")
            )
        
        precedents = prec_query.all()
        
        # Calculate similarities
        results = []
        for prec in precedents:
            if prec.embedding_vector:
                prec_embedding = np.array(prec.embedding_vector)
                similarity = self._cosine_similarity(query_embedding, prec_embedding)
                
                results.append({
                    "id": prec.id,
                    "citation": prec.case_citation,
                    "case_name": prec.case_name,
                    "jurisdiction": prec.jurisdiction,
                    "summary": prec.summary[:500],
                    "outcome": prec.outcome,
                    "similarity": round(float(similarity), 4)
                })
        
        results.sort(key=lambda x: x["similarity"], reverse=True)
        
        return results[:limit]
    
    def find_similar_cases(
        self, 
        case_description: str,
        exclude_case_id: Optional[int] = None,
        limit: int = 5,
        db: Session = None
    ) -> List[Dict[str, Any]]:
        """Find cases with similar descriptions."""
        if not db:
            return []
        
        from app.models.case import Case
        
        query_embedding = self.generate_embedding(case_description)
        
        # Get all cases with descriptions
        case_query = db.query(Case).filter(Case.description.isnot(None))
        if exclude_case_id:
            case_query = case_query.filter(Case.id != exclude_case_id)
        
        cases = case_query.all()
        
        results = []
        for case in cases:
            if case.description:
                case_embedding = self.generate_embedding(case.description)
                similarity = self._cosine_similarity(query_embedding, case_embedding)
                
                results.append({
                    "id": case.id,
                    "case_number": case.case_number,
                    "title": case.title,
                    "case_type": case.case_type.value,
                    "status": case.status.value,
                    "similarity": round(float(similarity), 4)
                })
        
        results.sort(key=lambda x: x["similarity"], reverse=True)
        
        return results[:limit]
    
    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        """Calculate cosine similarity between two vectors."""
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        
        if norm_a == 0 or norm_b == 0:
            return 0.0
        
        return np.dot(a, b) / (norm_a * norm_b)
    
    def cluster_documents(self, documents: List[Document], n_clusters: int = 5) -> Dict[str, Any]:
        """Cluster documents using K-Means."""
        from sklearn.cluster import KMeans
        
        if len(documents) < n_clusters:
            n_clusters = len(documents)
        
        if n_clusters < 2:
            return {"clusters": [], "labels": []}
        
        # Get embeddings
        embeddings = []
        valid_docs = []
        
        for doc in documents:
            if doc.embedding_vector:
                embeddings.append(doc.embedding_vector)
                valid_docs.append(doc)
        
        if len(valid_docs) < n_clusters:
            return {"clusters": [], "labels": []}
        
        X = np.array(embeddings)
        
        # Fit K-Means
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X)
        
        # Organize results
        clusters = {i: [] for i in range(n_clusters)}
        for doc, label in zip(valid_docs, labels):
            clusters[label].append({
                "id": doc.id,
                "filename": doc.original_filename,
                "doc_type": doc.doc_type.value
            })
        
        return {
            "clusters": [
                {"cluster_id": i, "documents": docs}
                for i, docs in clusters.items()
            ],
            "labels": labels.tolist()
        }
