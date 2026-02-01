"""
Quick test script to verify all modules load correctly
Run this before starting the server to check setup
"""

import sys

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing module imports...")
    
    try:
        print("  ✓ FastAPI", end="")
        import fastapi
        print(" - OK")
    except ImportError as e:
        print(f" - FAILED: {e}")
        return False
    
    try:
        print("  ✓ OpenAI", end="")
        import openai
        print(" - OK")
    except ImportError as e:
        print(f" - FAILED: {e}")
        return False
    
    try:
        print("  ✓ Whisper", end="")
        import whisper
        print(" - OK")
    except ImportError as e:
        print(f" - FAILED: {e}")
        return False
    
    try:
        print("  ✓ Sentence Transformers", end="")
        from sentence_transformers import SentenceTransformer
        print(" - OK")
    except ImportError as e:
        print(f" - FAILED: {e}")
        return False
    
    try:
        print("  ✓ spaCy", end="")
        import spacy
        print(" - OK")
    except ImportError as e:
        print(f" - FAILED: {e}")
        return False
    
    return True


def test_spacy_model():
    """Test that spaCy model is installed"""
    print("\nTesting spaCy model...")
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print("  ✓ spaCy model 'en_core_web_sm' - OK")
        return True
    except OSError:
        print("  ✗ spaCy model 'en_core_web_sm' not found")
        print("    Run: python -m spacy download en_core_web_sm")
        return False


def test_env_file():
    """Test that .env file exists"""
    print("\nTesting environment configuration...")
    import os
    from pathlib import Path
    
    if Path(".env").exists():
        print("  ✓ .env file found")
        
        from dotenv import load_dotenv
        load_dotenv()
        
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key and api_key != "your_openai_api_key_here":
            print("  ✓ OPENAI_API_KEY is set")
            return True
        else:
            print("  ✗ OPENAI_API_KEY not configured in .env")
            print("    Please add your OpenAI API key to .env file")
            return False
    else:
        print("  ✗ .env file not found")
        print("    Copy .env.example to .env and add your API key")
        return False


def test_modules():
    """Test that our custom modules load"""
    print("\nTesting custom modules...")
    
    modules = [
        "stt",
        "question_engine",
        "nlp_evaluator",
        "scorer",
        "feedback",
        "report"
    ]
    
    all_ok = True
    for module in modules:
        try:
            print(f"  ✓ {module}.py", end="")
            __import__(module)
            print(" - OK")
        except Exception as e:
            print(f" - FAILED: {e}")
            all_ok = False
    
    return all_ok


def main():
    """Run all tests"""
    print("="*60)
    print("AI Interviewer - Setup Verification")
    print("="*60)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("spaCy Model", test_spacy_model()))
    results.append(("Environment", test_env_file()))
    results.append(("Custom Modules", test_modules()))
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status} - {name}")
    
    all_passed = all(r[1] for r in results)
    
    if all_passed:
        print("\n✓ All tests passed! You're ready to run the server.")
        print("\nStart the server with:")
        print("  python main.py")
        return 0
    else:
        print("\n✗ Some tests failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
