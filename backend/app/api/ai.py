from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Optional, List

from app.core.database import get_db
from app.core.config import settings
from app.models.case import Case
from app.models.ai_insight import AIInsight
from app.models.document import Document
from app.schemas.ai_insight import AIInsightCreate, AIInsightResponse
from app.api.auth import get_current_user
from app.ml.llm_service import LLMService
from datetime import datetime
from app.ml.embeddings import EmbeddingService

router = APIRouter()


@router.post("/cases/{case_id}/generate-strategy")
def generate_legal_strategy(
    case_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Generate legal strategy recommendations for a case."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    llm_service = LLMService()
    
    # Get case documents for context
    documents = db.query(Document).filter(
        Document.case_id == case_id,
        Document.processing_status == "completed"
    ).all()
    
    doc_texts = [d.ocr_text_content for d in documents if d.ocr_text_content][:5]
    
    strategy = llm_service.generate_legal_strategy(
        case_title=case.title,
        case_type=case.case_type.value,
        description=case.description or "",
        documents=doc_texts
    )
    
    # Save insight
    insight = AIInsight(
        case_id=case_id,
        insight_type="strategy",
        title="Legal Strategy Recommendations",
        summary=strategy.get("summary", ""),
        generated_report_json=strategy,
        model_version="gpt-4" if not settings.USE_LOCAL_LLM else settings.LOCAL_LLM_MODEL,
        model_provider="openai" if not settings.USE_LOCAL_LLM else "ollama",
        confidence_score=strategy.get("confidence", 0.7)
    )
    db.add(insight)
    db.commit()
    
    return {
        "case_id": case_id,
        "strategy": strategy,
        "insight_id": insight.id
    }


@router.post("/cases/{case_id}/draft-motion")
def draft_motion(
    case_id: int,
    motion_type: str,
    specific_issues: Optional[List[str]] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Generate a draft motion or brief."""
    case = db.query(Case).filter(Case.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    
    llm_service = LLMService()
    
    draft = llm_service.draft_legal_document(
        document_type=motion_type,
        case_title=case.title,
        case_type=case.case_type.value,
        facts=case.description or "",
        jurisdiction=case.court_jurisdiction or "",
        specific_issues=specific_issues or []
    )
    
    return {
        "case_id": case_id,
        "motion_type": motion_type,
        "draft": draft,
        "requires_review": True
    }


@router.post("/chat")
def ai_chat(
    query: str,
    case_id: Optional[int] = None,
    context_documents: Optional[List[int]] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Chat with AI legal assistant."""
    llm_service = LLMService()
    embedding_service = EmbeddingService()
    
    # Build context
    context = []
    
    # Add case context if specified
    if case_id:
        case = db.query(Case).filter(Case.id == case_id).first()
        if case:
            context.append(f"Case: {case.title} ({case.case_type.value})")
            context.append(f"Status: {case.status.value}")
    
    # Add relevant documents
    if context_documents:
        docs = db.query(Document).filter(Document.id.in_(context_documents)).all()
        for doc in docs:
            if doc.ocr_text_content:
                context.append(f"Document '{doc.original_filename}': {doc.ocr_text_content[:1000]}...")
    else:
        # Semantic search for relevant documents
        search_results = embedding_service.search_documents(query, case_id, limit=3)
        for result in search_results:
            if result.get("text"):
                context.append(f"Relevant document content: {result['text'][:1000]}...")
    
    # Search precedents
    precedents = embedding_service.search_precedents(query, limit=2)
    for prec in precedents:
        context.append(f"Precedent: {prec.get('citation', '')} - {prec.get('summary', '')[:500]}...")
    
    response = llm_service.legal_chat(query, context)
    
    return {
        "query": query,
        "response": response,
        "context_used": {
            "case_id": case_id,
            "documents_searched": len(context_documents or []),
            "precedents_found": len(precedents)
        }
    }


@router.get("/insights", response_model=list[AIInsightResponse])
def list_ai_insights(
    case_id: Optional[int] = None,
    insight_type: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """List AI-generated insights."""
    query = db.query(AIInsight)
    
    if case_id:
        query = query.filter(AIInsight.case_id == case_id)
    if insight_type:
        query = query.filter(AIInsight.insight_type == insight_type)
    
    insights = query.order_by(AIInsight.created_at.desc()).limit(50).all()
    return insights


@router.post("/insights/{insight_id}/review")
def review_insight(
    insight_id: int,
    status: str,  # approved, rejected, modified
    notes: Optional[str] = None,
    was_useful: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Review an AI insight."""
    insight = db.query(AIInsight).filter(AIInsight.id == insight_id).first()
    if not insight:
        raise HTTPException(status_code=404, detail="Insight not found")
    
    insight.review_status = status
    insight.reviewer_notes = notes
    insight.was_useful = was_useful
    insight.reviewed_by = current_user.id
    insight.reviewed_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Review submitted", "insight_id": insight_id}
from datetime import datetime
