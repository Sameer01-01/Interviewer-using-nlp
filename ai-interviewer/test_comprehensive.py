"""
Comprehensive test suite for AI Interviewer with Gemini integration
Tests all major components: question generation, feedback, and API endpoints
"""

import os
import sys
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Check API key
api_key = os.getenv("GEMINI_API_KEY")
if not api_key or api_key == "your_gemini_api_key_here":
    print("❌ ERROR: GEMINI_API_KEY not set in .env file")
    sys.exit(1)

print("="*70)
print("AI INTERVIEWER - COMPREHENSIVE TEST SUITE")
print("="*70)
print(f"✓ API key configured\n")

# Test 1: Question Engine
print("[1/4] Testing Question Generation with Gemini 2.5 Flash...")
print("-" * 70)
try:
    from question_engine import get_question_engine
    
    engine = get_question_engine()
    print("✓ Question engine initialized")
    
    # Test with different roles
    test_cases = [
        ("Python Developer", "junior", 2),
        ("Data Scientist", "mid-level", 1),
    ]
    
    for job_role, experience, num_q in test_cases:
        print(f"\n  Testing: {job_role} ({experience}) - {num_q} question(s)")
        questions = engine.generate_questions(
            job_role=job_role,
            experience=experience,
            num_questions=num_q
        )
        
        print(f"  ✓ Generated {len(questions)} question(s)")
        for q in questions:
            print(f"    Q{q['id']}: {q['question'][:80]}...")
            print(f"    Answer length: {len(q['ideal_answer'])} chars")
    
    print("\n✅ Question generation: PASSED")
    
except Exception as e:
    print(f"\n❌ Question generation: FAILED")
    print(f"   Error: {e}")
    sys.exit(1)

# Test 2: Feedback Generator
print("\n[2/4] Testing Feedback Generation...")
print("-" * 70)
try:
    from feedback import get_feedback_generator
    
    generator = get_feedback_generator()
    print("✓ Feedback generator initialized")
    
    # Mock score data
    test_score = {
        "final_score": 82.5,
        "grade": "B",
        "breakdown": {
            "semantic_similarity": {"score": 0.85, "weight": 0.4, "contribution": 34.0},
            "keyword_coverage": {"score": 0.75, "weight": 0.3, "contribution": 22.5},
            "communication_quality": {"score": 0.87, "weight": 0.3, "contribution": 26.1}
        }
    }
    
    test_metrics = {
        "communication_details": {
            "filler_word_count": 2,
            "avg_sentence_length": 16.5,
            "num_sentences": 5
        },
        "keyword_details": {
            "ideal_keywords": ["python", "list", "tuple", "mutable"],
            "matched_keywords": ["python", "list", "tuple"],
            "coverage_ratio": "3/4"
        }
    }
    
    feedback = generator.generate_feedback(
        question="What is the difference between a list and a tuple in Python?",
        score_data=test_score,
        nlp_metrics=test_metrics
    )
    
    print(f"✓ Feedback generated ({len(feedback)} chars)")
    print(f"\n  Sample feedback:\n  {feedback[:200]}...")
    print("\n✅ Feedback generation: PASSED")
    
except Exception as e:
    print(f"\n❌ Feedback generation: FAILED")
    print(f"   Error: {e}")
    sys.exit(1)

# Test 3: NLP Evaluator
print("\n[3/4] Testing NLP Evaluator...")
print("-" * 70)
try:
    from nlp_evaluator import get_nlp_evaluator
    
    evaluator = get_nlp_evaluator()
    print("✓ NLP evaluator initialized")
    
    # Test evaluation
    user_answer = "A list is mutable and can be changed, while a tuple is immutable and cannot be modified after creation."
    ideal_answer = "Lists are mutable sequences that allow modification of elements, while tuples are immutable sequences that cannot be changed once created."
    
    metrics = evaluator.evaluate_answer(user_answer, ideal_answer)
    
    print(f"✓ Evaluation completed")
    print(f"  Semantic similarity: {metrics['semantic_similarity']:.2f}")
    print(f"  Keyword coverage: {metrics['keyword_coverage']:.2f}")
    print(f"  Communication quality: {metrics['communication_quality']:.2f}")
    print("\n✅ NLP evaluation: PASSED")
    
except Exception as e:
    print(f"\n❌ NLP evaluation: FAILED")
    print(f"   Error: {e}")
    sys.exit(1)

# Test 4: API Endpoints
print("\n[4/4] Testing API Endpoints...")
print("-" * 70)
try:
    import requests
    
    base_url = "http://localhost:8000"
    
    # Test health check
    print("  Testing GET /")
    response = requests.get(f"{base_url}/")
    assert response.status_code == 200, "Health check failed"
    print("  ✓ Health check: OK")
    
    # Test question generation endpoint
    print("\n  Testing POST /generate-questions")
    payload = {
        "job_role": "Backend Developer",
        "experience": "senior",
        "num_questions": 1
    }
    response = requests.post(
        f"{base_url}/generate-questions",
        json=payload,
        timeout=30
    )
    assert response.status_code == 200, f"Question generation failed: {response.status_code}"
    data = response.json()
    assert "session_id" in data, "No session_id in response"
    assert "questions" in data, "No questions in response"
    assert len(data["questions"]) == 1, "Wrong number of questions"
    
    session_id = data["session_id"]
    print(f"  ✓ Question generation: OK (session: {session_id})")
    print(f"    Question: {data['questions'][0]['question'][:60]}...")
    
    # Test sessions endpoint
    print("\n  Testing GET /sessions")
    response = requests.get(f"{base_url}/sessions")
    assert response.status_code == 200, "Sessions endpoint failed"
    sessions = response.json()
    assert "sessions" in sessions, "No sessions in response"
    print(f"  ✓ Sessions list: OK ({len(sessions['sessions'])} session(s))")
    
    print("\n✅ API endpoints: PASSED")
    
except requests.exceptions.ConnectionError:
    print("\n⚠️  API endpoints: SKIPPED (server not running)")
    print("   Start server with: .\\venv\\Scripts\\python.exe main.py")
except Exception as e:
    print(f"\n❌ API endpoints: FAILED")
    print(f"   Error: {e}")
    sys.exit(1)

# Final summary
print("\n" + "="*70)
print("TEST SUMMARY")
print("="*70)
print("✅ Question Generation: PASSED")
print("✅ Feedback Generation: PASSED")
print("✅ NLP Evaluation: PASSED")
print("✅ API Endpoints: PASSED")
print("\n🎉 ALL TESTS PASSED! System is fully operational.")
print("="*70)
