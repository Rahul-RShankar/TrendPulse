from sqlalchemy.orm import Session
from ..models import Keyword

class ScoringService:
    def __init__(self, db: Session):
        self.db = db

    def calculate_score(self, keyword: Keyword) -> float:
        # Intent weights
        weights = {
            "How-to": 1.5,
            "Informational": 1.0,
            "Commercial": 1.2,
            "Transactional": 1.5
        }
        
        intent_weight = weights.get(keyword.search_intent, 1.0)
        
        # Competition level numeric mapping
        comp_mapping = {
            "Low": 0.5,
            "Medium": 1.0,
            "High": 2.0
        }
        comp_level = comp_mapping.get(keyword.competition_level, 1.0)
        
        # Formula: (Volume * Growth * Intent) / Competition
        # Adding a small constant to prevent division by zero or overly high scores
        score = (keyword.estimated_search_volume * keyword.growth_rate * intent_weight) / (comp_level + 0.1)
        
        # Normalize score to a 0-100 range (approximate scaling)
        normalized_score = min(max(score / 1000, 0), 100)
        return round(normalized_score, 2)

    def process_queued_keywords(self):
        keywords = self.db.query(Keyword).filter(Keyword.status == 'discovered').all()
        for kw in keywords:
            kw.opportunity_score = self.calculate_score(kw)
            kw.status = 'scored'
        
        self.db.commit()
