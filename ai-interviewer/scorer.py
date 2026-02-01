"""
Scoring Module
Combines NLP metrics into a final weighted score
"""

from typing import Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Scorer:
    """Weighted scoring formula for interview answers"""
    
    # Default weights (must sum to 1.0)
    DEFAULT_WEIGHTS = {
        "semantic_similarity": 0.40,  # 40% - How close to ideal answer
        "keyword_coverage": 0.30,     # 30% - Key concepts mentioned
        "communication_quality": 0.30  # 30% - Fluency and clarity
    }
    
    def __init__(self, weights: Dict[str, float] = None):
        """
        Initialize scorer with custom weights
        
        Args:
            weights: Custom weight dictionary (optional)
        """
        self.weights = weights or self.DEFAULT_WEIGHTS
        
        # Validate weights
        total = sum(self.weights.values())
        if abs(total - 1.0) > 0.01:
            logger.warning(f"Weights sum to {total}, normalizing to 1.0")
            # Normalize weights
            self.weights = {k: v/total for k, v in self.weights.items()}
    
    def calculate_score(self, nlp_metrics: Dict) -> Dict:
        """
        Calculate final score from NLP metrics
        
        Args:
            nlp_metrics: Dictionary from NLPEvaluator.evaluate_answer()
            
        Returns:
            Dict with final score and breakdown
        """
        # Extract individual scores (0-1 range)
        semantic = nlp_metrics.get("semantic_similarity", 0.0)
        keyword = nlp_metrics.get("keyword_coverage", 0.0)
        communication = nlp_metrics.get("communication_quality", 0.0)
        
        # Calculate weighted score
        weighted_score = (
            semantic * self.weights["semantic_similarity"] +
            keyword * self.weights["keyword_coverage"] +
            communication * self.weights["communication_quality"]
        )
        
        # Convert to 0-100 scale
        final_score = weighted_score * 100
        
        # Create breakdown
        breakdown = {
            "semantic_similarity": {
                "score": semantic,
                "weight": self.weights["semantic_similarity"],
                "contribution": semantic * self.weights["semantic_similarity"] * 100
            },
            "keyword_coverage": {
                "score": keyword,
                "weight": self.weights["keyword_coverage"],
                "contribution": keyword * self.weights["keyword_coverage"] * 100
            },
            "communication_quality": {
                "score": communication,
                "weight": self.weights["communication_quality"],
                "contribution": communication * self.weights["communication_quality"] * 100
            }
        }
        
        logger.info(f"Final score: {final_score:.2f}/100")
        
        return {
            "final_score": round(final_score, 2),
            "breakdown": breakdown,
            "grade": self._get_grade(final_score)
        }
    
    def _get_grade(self, score: float) -> str:
        """Convert numeric score to letter grade"""
        if score >= 90:
            return "A"
        elif score >= 80:
            return "B"
        elif score >= 70:
            return "C"
        elif score >= 60:
            return "D"
        else:
            return "F"


def calculate_final_score(nlp_metrics: Dict, weights: Dict[str, float] = None) -> Dict:
    """
    Convenience function to calculate score
    
    Args:
        nlp_metrics: NLP evaluation metrics
        weights: Optional custom weights
        
    Returns:
        Score dictionary
    """
    scorer = Scorer(weights)
    return scorer.calculate_score(nlp_metrics)


if __name__ == "__main__":
    # Test the scorer
    test_metrics = {
        "semantic_similarity": 0.85,
        "keyword_coverage": 0.70,
        "communication_quality": 0.90
    }
    
    result = calculate_final_score(test_metrics)
    print("\nTest Score:")
    print(f"Final Score: {result['final_score']}/100 (Grade: {result['grade']})")
    print("\nBreakdown:")
    for metric, data in result['breakdown'].items():
        print(f"  {metric}: {data['score']:.2f} × {data['weight']:.2f} = {data['contribution']:.2f}")
