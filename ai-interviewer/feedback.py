"""
Feedback Generator Module
Uses LLM to generate human-readable feedback based on NLP scores
IMPORTANT: LLM receives only scores, NOT the actual answer
"""

import os
import google.generativeai as genai
from typing import Dict
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class FeedbackGenerator:
    """LLM-based feedback generator using Google Gemini and NLP scores"""
    
    def __init__(self, api_key: str = None):
        """
        Initialize feedback generator
        
        Args:
            api_key: Google AI API key (or use GEMINI_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("Google AI API key is required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        logger.info("Feedback Generator initialized with Gemini 2.5 Flash")
    
    def generate_feedback(
        self, 
        question: str,
        score_data: Dict,
        nlp_metrics: Dict
    ) -> str:
        """
        Generate constructive feedback based on NLP scores
        
        Args:
            question: The interview question
            score_data: Score breakdown from scorer.py
            nlp_metrics: Detailed NLP metrics
            
        Returns:
            Human-readable feedback string
        """
        logger.info("Generating feedback from NLP scores...")
        
        # Extract key metrics
        final_score = score_data["final_score"]
        grade = score_data["grade"]
        breakdown = score_data["breakdown"]
        
        # Communication details
        comm_details = nlp_metrics.get("communication_details", {})
        keyword_details = nlp_metrics.get("keyword_details", {})
        
        # Build context for LLM (scores only, not the answer)
        prompt = f"""You are an expert interview coach providing constructive feedback to a candidate.

Interview Question: "{question}"

Performance Metrics (from NLP analysis):
- Overall Score: {final_score:.1f}/100 (Grade: {grade})
- Semantic Similarity: {breakdown['semantic_similarity']['score']:.2f} (how close to ideal answer)
- Keyword Coverage: {breakdown['keyword_coverage']['score']:.2f} (key concepts mentioned)
- Communication Quality: {breakdown['communication_quality']['score']:.2f} (fluency and clarity)

Communication Details:
- Filler words used: {comm_details.get('filler_word_count', 0)}
- Average sentence length: {comm_details.get('avg_sentence_length', 0):.1f} words
- Number of sentences: {comm_details.get('num_sentences', 0)}

Keyword Coverage:
- Expected keywords: {len(keyword_details.get('ideal_keywords', []))}
- Keywords mentioned: {len(keyword_details.get('matched_keywords', []))}
- Coverage ratio: {keyword_details.get('coverage_ratio', 'N/A')}

Based on these metrics, provide:
1. A brief summary of the candidate's performance (2-3 sentences)
2. Specific strengths (what they did well)
3. Areas for improvement (what could be better)
4. Actionable advice for future interviews

Keep feedback:
- Constructive and encouraging
- Specific to the metrics
- Professional and helpful
- Around 150-200 words total

Do NOT make assumptions about what the candidate said - focus only on the metrics provided."""

        try:
            response = self.model.generate_content(
                f"""You are a supportive interview coach who provides constructive feedback based on performance metrics.

{prompt}""",
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=400,
                )
            )
            
            feedback = response.text.strip()
            logger.info("Feedback generated successfully")
            return feedback
            
        except Exception as e:
            logger.error(f"Error generating feedback: {e}")
            # Fallback to simple feedback
            return self._generate_simple_feedback(final_score, breakdown)
    
    def _generate_simple_feedback(self, score: float, breakdown: Dict) -> str:
        """Fallback feedback without LLM"""
        if score >= 80:
            performance = "excellent"
            advice = "Keep up the great work!"
        elif score >= 60:
            performance = "good"
            advice = "With some refinement, you'll excel in interviews."
        else:
            performance = "needs improvement"
            advice = "Focus on practicing your answers and improving clarity."
        
        return f"""Your performance was {performance} with a score of {score:.1f}/100.

Strengths: Your answer demonstrated understanding of the topic.

Areas for improvement: Consider working on semantic accuracy, keyword coverage, and communication fluency.

{advice}"""


# Global instance
_feedback_generator: FeedbackGenerator = None


def get_feedback_generator(api_key: str = None) -> FeedbackGenerator:
    """Get or create feedback generator instance"""
    global _feedback_generator
    if _feedback_generator is None:
        _feedback_generator = FeedbackGenerator(api_key)
    return _feedback_generator


if __name__ == "__main__":
    # Test feedback generator
    from dotenv import load_dotenv
    load_dotenv()
    
    generator = FeedbackGenerator()
    
    test_score = {
        "final_score": 75.5,
        "grade": "C",
        "breakdown": {
            "semantic_similarity": {"score": 0.80, "weight": 0.4, "contribution": 32.0},
            "keyword_coverage": {"score": 0.65, "weight": 0.3, "contribution": 19.5},
            "communication_quality": {"score": 0.80, "weight": 0.3, "contribution": 24.0}
        }
    }
    
    test_metrics = {
        "communication_details": {
            "filler_word_count": 5,
            "avg_sentence_length": 18.5,
            "num_sentences": 4
        },
        "keyword_details": {
            "ideal_keywords": ["python", "framework", "django", "mvc"],
            "matched_keywords": ["python", "framework"],
            "coverage_ratio": "2/4"
        }
    }
    
    feedback = generator.generate_feedback(
        "What is Django and how does it work?",
        test_score,
        test_metrics
    )
    
    print("\nGenerated Feedback:")
    print(feedback)
