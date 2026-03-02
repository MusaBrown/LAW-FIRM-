import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import os
import pickle

from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import xgboost as xgb

from app.models.case import Case, CaseType, CaseStatus
from app.models.client import Client
from sqlalchemy.orm import Session


class CaseOutcomePredictor:
    """ML model for predicting case outcomes."""
    
    def __init__(self, model_path: Optional[str] = None):
        self.model = None
        self.label_encoder = LabelEncoder()
        self.feature_names = [
            'case_type_encoded',
            'jurisdiction_risk',
            'client_type_encoded',
            'case_value_log',
            'priority_encoded',
            'has_opposing_counsel',
            'days_open',
            'month_opened',
        ]
        self.model_path = model_path or "./models/case_predictor.pkl"
        self._load_or_create_model()
    
    def _load_or_create_model(self):
        """Load existing model or create new one."""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                data = pickle.load(f)
                self.model = data['model']
                self.label_encoder = data['label_encoder']
        else:
            # Initialize with default model
            self.model = GradientBoostingClassifier(
                n_estimators=100,
                learning_rate=0.1,
                max_depth=5,
                random_state=42
            )
    
    def _extract_features(self, case: Case, db: Session) -> np.ndarray:
        """Extract features from a case."""
        features = []
        
        # Case type encoding
        case_types = list(CaseType)
        features.append(case_types.index(case.case_type))
        
        # Jurisdiction risk score (simplified)
        jurisdiction_risk = self._get_jurisdiction_risk(case.court_jurisdiction)
        features.append(jurisdiction_risk)
        
        # Client type
        client = db.query(Client).filter(Client.id == case.client_id).first()
        client_type_val = 0 if client and client.client_type.value == 'individual' else 1
        features.append(client_type_val)
        
        # Case value (log scale)
        value = float(case.financial_value) if case.financial_value else 0
        features.append(np.log1p(value))
        
        # Priority
        priority_map = {'low': 0, 'medium': 1, 'high': 2, 'urgent': 3}
        features.append(priority_map.get(case.priority_level.value, 1))
        
        # Has opposing counsel
        features.append(1 if case.opposing_counsel_name else 0)
        
        # Days since opened
        days_open = (datetime.utcnow() - case.open_date).days
        features.append(days_open)
        
        # Month opened (seasonality)
        features.append(case.open_date.month)
        
        return np.array(features).reshape(1, -1)
    
    def _get_jurisdiction_risk(self, jurisdiction: Optional[str]) -> float:
        """Get risk score for a jurisdiction (simplified)."""
        if not jurisdiction:
            return 0.5
        
        # Simplified risk scoring
        jurisdiction = jurisdiction.lower()
        if any(x in jurisdiction for x in ['federal', 'circuit']):
            return 0.7  # Higher complexity
        elif 'state' in jurisdiction:
            return 0.5
        elif any(x in jurisdiction for x in ['county', 'municipal']):
            return 0.3
        return 0.5
    
    def predict(self, case: Case, db: Session) -> Dict[str, Any]:
        """Predict case outcome."""
        features = self._extract_features(case, db)
        
        # If model not trained, use heuristic prediction
        if not hasattr(self.model, 'classes_'):
            return self._heuristic_prediction(case, features[0])
        
        # Get prediction probabilities
        probabilities = self.model.predict_proba(features)[0]
        predicted_class = self.model.predict(features)[0]
        
        # Calculate confidence
        max_prob = max(probabilities)
        confidence = max_prob
        
        # Map to outcomes
        outcomes = ['favorable_settlement', 'trial_win', 'trial_loss', 'dismissed']
        outcome_probs = dict(zip(outcomes, probabilities))
        
        # Determine predicted outcome
        predicted_outcome = outcomes[predicted_class] if predicted_class < len(outcomes) else 'unknown'
        
        # Calculate win probability (favorable settlement + trial win)
        win_prob = outcome_probs.get('favorable_settlement', 0) + outcome_probs.get('trial_win', 0)
        
        # Calculate risk score (inverse of win prob, adjusted)
        risk_score = int((1 - win_prob) * 100)
        
        # Get feature importance (SHAP-like)
        if hasattr(self.model, 'feature_importances_'):
            importances = self.model.feature_importances_
            key_factors = [
                {"factor": name, "impact": float(imp)}
                for name, imp in zip(self.feature_names, importances)
            ]
            key_factors.sort(key=lambda x: x['impact'], reverse=True)
        else:
            key_factors = []
        
        return {
            "predicted_outcome": predicted_outcome,
            "win_probability": round(win_prob * 100, 2),
            "risk_score": risk_score,
            "predicted_resolution_days": self._estimate_resolution_days(case),
            "confidence": round(confidence, 3),
            "key_factors": key_factors[:5],
            "outcome_probabilities": {k: round(v, 3) for k, v in outcome_probs.items()}
        }
    
    def _heuristic_prediction(self, case: Case, features: np.ndarray) -> Dict[str, Any]:
        """Fallback heuristic prediction when model isn't trained."""
        # Base win probability
        win_prob = 0.5
        
        # Adjust based on priority
        priority_adjust = {'low': 0.05, 'medium': 0, 'high': -0.05, 'urgent': -0.1}
        win_prob += priority_adjust.get(case.priority_level.value, 0)
        
        # Adjust based on having opposing counsel
        if case.opposing_counsel_name:
            win_prob -= 0.05  # Slightly more complex
        
        # Adjust based on case type
        type_adjust = {
            'criminal': -0.1,
            'civil': 0,
            'corporate': 0.05,
            'contract': 0.1,
        }
        win_prob += type_adjust.get(case.case_type.value, 0)
        
        # Clamp to valid range
        win_prob = max(0.1, min(0.9, win_prob))
        
        risk_score = int((1 - win_prob) * 100)
        
        return {
            "predicted_outcome": "favorable_settlement" if win_prob > 0.5 else "trial_needed",
            "win_probability": round(win_prob * 100, 2),
            "risk_score": risk_score,
            "predicted_resolution_days": self._estimate_resolution_days(case),
            "confidence": 0.5,
            "key_factors": [
                {"factor": "case_priority", "impact": priority_adjust.get(case.priority_level.value, 0)},
                {"factor": "case_type", "impact": type_adjust.get(case.case_type.value, 0)},
                {"factor": "opposing_counsel", "impact": -0.05 if case.opposing_counsel_name else 0},
            ],
            "outcome_probabilities": {
                "favorable_settlement": round(win_prob, 3),
                "trial_win": round((1-win_prob) * 0.4, 3),
                "trial_loss": round((1-win_prob) * 0.4, 3),
                "dismissed": round((1-win_prob) * 0.2, 3),
            }
        }
    
    def _estimate_resolution_days(self, case: Case) -> int:
        """Estimate days to resolution based on case characteristics."""
        base_days = {
            'criminal': 180,
            'civil': 365,
            'corporate': 540,
            'family': 120,
            'real_estate': 90,
            'intellectual_property': 730,
            'employment': 270,
            'immigration': 450,
            'personal_injury': 450,
            'contract': 180,
        }
        
        days = base_days.get(case.case_type.value, 365)
        
        # Adjust for priority
        priority_multipliers = {'low': 1.2, 'medium': 1.0, 'high': 0.8, 'urgent': 0.6}
        days *= priority_multipliers.get(case.priority_level.value, 1.0)
        
        return int(days)
    
    def train(self, cases: List[Case], outcomes: List[str], db: Session):
        """Train the model on historical cases."""
        X = []
        y = []
        
        for case, outcome in zip(cases, outcomes):
            features = self._extract_features(case, db)
            X.append(features[0])
            y.append(outcome)
        
        X = np.array(X)
        y = self.label_encoder.fit_transform(y)
        
        # Train model
        self.model.fit(X, y)
        
        # Save model
        os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
        with open(self.model_path, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'label_encoder': self.label_encoder
            }, f)
    
    def batch_predict(self, cases: List[Case], db: Session) -> List[Dict[str, Any]]:
        """Predict outcomes for multiple cases."""
        return [self.predict(case, db) for case in cases]
