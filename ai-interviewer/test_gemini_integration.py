"""
Test script to verify Gemini API integration
Tests question generation and feedback generation
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Check if API key is set
api_key = os.getenv("GEMINI_API_KEY")
if not api_key or api_key == "your_gemini_api_key_here":
    print("❌ ERROR: GEMINI_API_KEY not set in .env file")
    print("\nPlease:")
    print("1. Get your free API key at: https://makersuite.google.com/app/apikey")
    print("2. Add it to your .env file: GEMINI_API_KEY=your-api-key-here")
    sys.exit(1)

print("✓ API key found")
print("\n" + "="*60)
print("Testing Gemini API Integration")
print("="*60)

# Test 1: Question Engine
print("\n[1/2] Testing Question Generation...")
try:
    from question_engine import get_question_engine
    
    engine = get_question_engine()
    print("✓ Question engine initialized")
    
    questions = engine.generate_questions(
        job_role="Python Developer",
        experience="junior",
        num_questions=2
    )
    
    print(f"✓ Generated {len(questions)} questions")
    print("\nSample Question:")
    print(f"  Q: {questions[0]['question']}")
    print(f"  Ideal Answer: {questions[0]['ideal_answer'][:100]}...")
    
except Exception as e:
    print(f"❌ Question generation failed: {e}")
    sys.exit(1)

# Test 2: Feedback Generator
print("\n[2/2] Testing Feedback Generation...")
try:
    from feedback import get_feedback_generator
    
    generator = get_feedback_generator()
    print("✓ Feedback generator initialized")
    
    # Mock score data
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
            "filler_word_count": 3,
            "avg_sentence_length": 15.0,
            "num_sentences": 4
        },
        "keyword_details": {
            "ideal_keywords": ["python", "list", "tuple"],
            "matched_keywords": ["python", "list"],
            "coverage_ratio": "2/3"
        }
    }
    
    feedback = generator.generate_feedback(
        question="What is the difference between a list and a tuple in Python?",
        score_data=test_score,
        nlp_metrics=test_metrics
    )
    
    print("✓ Feedback generated successfully")
    print(f"\nSample Feedback:\n{feedback[:200]}...")
    
except Exception as e:
    print(f"❌ Feedback generation failed: {e}")
    sys.exit(1)

print("\n" + "="*60)
print("✅ All tests passed! Gemini API integration successful")
print("="*60)
print("\nYou can now start the server with:")
print("  python main.py")
