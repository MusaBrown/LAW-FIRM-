import os
from typing import List, Dict, Any, Optional
import json

from openai import OpenAI
from app.core.config import settings


class LLMService:
    """Service for LLM-based legal document generation and analysis."""
    
    def __init__(self):
        self.use_local = settings.USE_LOCAL_LLM
        self.ollama_host = settings.OLLAMA_HOST
        self.model = settings.LOCAL_LLM_MODEL if self.use_local else settings.DEFAULT_LLM_MODEL
        
        if not self.use_local and settings.OPENAI_API_KEY:
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
        else:
            self.client = None
    
    def _call_llm(self, messages: List[Dict[str, str]], temperature: float = 0.3) -> str:
        """Call the appropriate LLM based on configuration."""
        if self.use_local:
            return self._call_ollama(messages, temperature)
        else:
            return self._call_openai(messages, temperature)
    
    def _call_openai(self, messages: List[Dict[str, str]], temperature: float = 0.3) -> str:
        """Call OpenAI API."""
        if not self.client:
            raise ValueError("OpenAI client not initialized. Check API key.")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=2000
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"OpenAI API error: {e}")
            return self._fallback_response()
    
    def _call_ollama(self, messages: List[Dict[str, str]], temperature: float = 0.3) -> str:
        """Call local Ollama instance."""
        import requests
        
        try:
            response = requests.post(
                f"{self.ollama_host}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "options": {"temperature": temperature}
                },
                timeout=120
            )
            response.raise_for_status()
            return response.json()["message"]["content"]
        except Exception as e:
            print(f"Ollama error: {e}")
            return self._fallback_response()
    
    def _fallback_response(self) -> str:
        """Return a fallback response when LLM is unavailable."""
        return json.dumps({
            "error": "LLM service unavailable",
            "summary": "Unable to generate analysis at this time. Please try again later.",
            "recommendations": [],
            "confidence": 0
        })
    
    def generate_legal_strategy(
        self,
        case_title: str,
        case_type: str,
        description: str,
        documents: List[str] = None
    ) -> Dict[str, Any]:
        """Generate legal strategy recommendations."""
        
        context = f"""Case Title: {case_title}
Case Type: {case_type}
Description: {description}

Key Documents:
"""
        if documents:
            for i, doc in enumerate(documents[:3], 1):
                context += f"\nDocument {i}: {doc[:2000]}...\n"
        
        messages = [
            {
                "role": "system",
                "content": """You are an expert legal strategist. Analyze the case and provide:
1. Key legal issues
2. Recommended strategies
3. Potential risks
4. Suggested next steps

Respond in JSON format with these keys: summary, key_issues (array), strategies (array), risks (array), next_steps (array), confidence (0-1)"""
            },
            {
                "role": "user",
                "content": f"Analyze this case and provide strategy recommendations:\n\n{context}"
            }
        ]
        
        response = self._call_llm(messages, temperature=0.3)
        
        try:
            # Try to parse as JSON
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0]
            else:
                json_str = response
            
            result = json.loads(json_str.strip())
            return result
        except json.JSONDecodeError:
            # Return structured response
            return {
                "summary": response[:500],
                "key_issues": [],
                "strategies": ["Review all case documents thoroughly"],
                "risks": ["LLM parsing error - manual review required"],
                "next_steps": ["Consult with senior attorney"],
                "confidence": 0.5
            }
    
    def draft_legal_document(
        self,
        document_type: str,
        case_title: str,
        case_type: str,
        facts: str,
        jurisdiction: str,
        specific_issues: List[str] = None
    ) -> Dict[str, Any]:
        """Draft a legal document (motion, brief, etc.)."""
        
        issues_text = ""
        if specific_issues:
            issues_text = "\nSpecific Issues to Address:\n" + "\n".join(f"- {issue}" for issue in specific_issues)
        
        prompt = f"""Draft a {document_type} for the following case:

Case Title: {case_title}
Case Type: {case_type}
Jurisdiction: {jurisdiction}

Facts:
{facts}
{issues_text}

Provide a professional legal document with proper formatting and citations where appropriate. Include placeholders like [CLIENT NAME] and [DATE] where specific information is needed."""

        messages = [
            {
                "role": "system",
                "content": "You are a skilled legal drafter. Create professional, well-structured legal documents following standard legal writing conventions."
            },
            {
                "role": "user",
                "content": prompt
            }
        ]
        
        response = self._call_llm(messages, temperature=0.4)
        
        return {
            "document_type": document_type,
            "draft": response,
            "jurisdiction": jurisdiction,
            "warnings": [
                "This is an AI-generated draft. It must be reviewed by a licensed attorney.",
                "Verify all citations and legal authorities.",
                "Ensure compliance with local court rules."
            ]
        }
    
    def legal_chat(self, query: str, context: List[str] = None) -> Dict[str, Any]:
        """Chat with the AI legal assistant."""
        
        context_text = ""
        if context:
            context_text = "\n\nContext:\n" + "\n".join(context)
        
        messages = [
            {
                "role": "system",
                "content": """You are a knowledgeable legal research assistant. You help attorneys with:
- Legal research questions
- Case analysis
- Document interpretation
- Procedural guidance

Important disclaimers to include when appropriate:
- This is not legal advice
- Consult official sources for citations
- Verify all information independently

Be concise but thorough. Cite sources when possible."""
            },
            {
                "role": "user",
                "content": f"{query}{context_text}"
            }
        ]
        
        response = self._call_llm(messages, temperature=0.5)
        
        return {
            "response": response,
            "sources": ["AI-generated analysis - verify independently"],
            "disclaimer": "This information is for research purposes only and does not constitute legal advice."
        }
    
    def summarize_document(self, document_text: str, max_length: int = 500) -> str:
        """Summarize a legal document."""
        
        # Truncate if too long
        if len(document_text) > 15000:
            document_text = document_text[:15000] + "..."
        
        messages = [
            {
                "role": "system",
                "content": "Summarize the following legal document concisely. Extract key points, parties involved, and main conclusions."
            },
            {
                "role": "user",
                "content": f"Please summarize this document:\n\n{document_text}"
            }
        ]
        
        return self._call_llm(messages, temperature=0.3)
    
    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract legal entities from text."""
        
        messages = [
            {
                "role": "system",
                "content": "Extract legal entities from the text. Return JSON with keys: parties, dates, statutes_cited, cases_cited, key_terms."
            },
            {
                "role": "user",
                "content": f"Extract entities from:\n\n{text[:5000]}"
            }
        ]
        
        response = self._call_llm(messages, temperature=0.1)
        
        try:
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0]
            else:
                json_str = response
            
            return json.loads(json_str.strip())
        except json.JSONDecodeError:
            return {
                "parties": [],
                "dates": [],
                "statutes_cited": [],
                "cases_cited": [],
                "key_terms": []
            }
    
    def analyze_contract(self, contract_text: str) -> Dict[str, Any]:
        """Analyze a contract for key clauses and risks."""
        
        if len(contract_text) > 15000:
            contract_text = contract_text[:15000] + "..."
        
        messages = [
            {
                "role": "system",
                "content": """Analyze this contract and identify:
1. Key clauses (parties, consideration, termination, etc.)
2. Potential risks or unfavorable terms
3. Missing standard clauses
4. Recommendations

Respond in JSON format."""
            },
            {
                "role": "user",
                "content": f"Analyze this contract:\n\n{contract_text}"
            }
        ]
        
        response = self._call_llm(messages, temperature=0.3)
        
        try:
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0]
            else:
                json_str = response
            
            return json.loads(json_str.strip())
        except json.JSONDecodeError:
            return {
                "key_clauses": [],
                "risks": ["Parsing error - manual review required"],
                "recommendations": ["Have an attorney review this contract"]
            }
