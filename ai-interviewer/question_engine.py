"""
Question Engine Module
Uses LLM to generate interview questions based on job role and experience
"""

import os
import google.generativeai as genai
from typing import List, Dict
import logging
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QuestionEngine:
    """LLM-based interview question generator using Google Gemini"""
    
    def __init__(self, api_key: str = None):
        """
        Initialize question engine with Google Gemini API
        
        Args:
            api_key: Google AI API key (or use GEMINI_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("Google AI API key is required")
        
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
        logger.info("Question Engine initialized with Gemini 2.5 Flash")
    
    def generate_questions(
        self, 
        job_role: str, 
        experience: str, 
        num_questions: int = 5
    ) -> List[Dict]:
        """
        Generate interview questions using LLM
        
        Args:
            job_role: Job title/role (e.g., "Python Developer")
            experience: Experience level (e.g., "junior", "mid-level", "senior")
            num_questions: Number of questions to generate
            
        Returns:
            List of question dictionaries with 'question' and 'ideal_answer'
        """
        logger.info(f"Generating {num_questions} questions for {job_role} ({experience})")
        
        # Create prompt for LLM
        prompt = f"""You are an expert technical interviewer. Generate {num_questions} interview questions for a {experience} {job_role} position.

For each question, provide:
1. The interview question
2. An ideal answer in PLAIN TEXT ONLY (no code, no markdown, no special formatting)

CRITICAL JSON FORMATTING RULES:
- Return ONLY a valid JSON array
- Do NOT include code examples in the ideal_answer
- Do NOT use markdown formatting (no ```, no *, no #)
- Keep ideal_answer as descriptive text explaining concepts
- All text must be properly escaped for JSON

Example format:
[
  {{
    "question": "What is the difference between X and Y?",
    "ideal_answer": "X is a concept that does A, while Y is a concept that does B. The main difference is C."
  }}
]

Make questions appropriate for {experience} level:
- Junior: Focus on fundamentals, basic concepts, definitions
- Mid-level: Include design patterns, best practices, comparisons
- Senior: Emphasize architecture, trade-offs, system design

Ensure questions are:
- Specific and technical
- Relevant to {job_role}
- Clear and unambiguous
- Answerable in 1-2 minutes of speaking

Return ONLY the JSON array with no additional text, code blocks, or markdown."""

        try:
            # Call Gemini API
            response = self.model.generate_content(
                f"""You are an expert technical interviewer who generates high-quality interview questions.

{prompt}""",
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=2000,
                )
            )
            
            # Parse response
            content = response.text.strip()
            logger.info(f"Raw Gemini response (first 500 chars): {content[:500]}")
            
            # Extract JSON (handle markdown code blocks)
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()
            
            # Try to find JSON array in the response
            import re
            json_match = re.search(r'\[\s*\{.*\}\s*\]', content, re.DOTALL)
            if json_match:
                content = json_match.group(0)
            
            logger.info(f"Extracted JSON (first 500 chars): {content[:500]}")
            
            questions = json.loads(content)
            
            # Add IDs to questions
            for i, q in enumerate(questions):
                q["id"] = i + 1
            
            logger.info(f"Successfully generated {len(questions)} questions")
            return questions
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM response as JSON: {e}")
            logger.error(f"Full response content: {content}")
            raise ValueError("LLM returned invalid JSON format")
        
        except Exception as e:
            logger.error(f"Error generating questions: {e}")
            raise


# Global instance
_question_engine: QuestionEngine = None


def get_question_engine(api_key: str = None) -> QuestionEngine:
    """Get or create question engine instance"""
    global _question_engine
    if _question_engine is None:
        _question_engine = QuestionEngine(api_key)
    return _question_engine


if __name__ == "__main__":
    # Test the question engine
    from dotenv import load_dotenv
    load_dotenv()
    
    engine = QuestionEngine()
    questions = engine.generate_questions(
        job_role="Python Developer",
        experience="mid-level",
        num_questions=3
    )
    
    print("\nGenerated Questions:")
    for q in questions:
        print(f"\nQ{q['id']}: {q['question']}")
        print(f"Ideal Answer: {q['ideal_answer'][:100]}...")
