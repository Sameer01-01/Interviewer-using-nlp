"""Quick test to see raw Gemini response"""
import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash')

prompt = """Generate 2 interview questions for a junior Python Developer position.

For each question, provide:
1. The interview question
2. An ideal/expected answer

Format your response as a JSON array with this structure:
[
  {
    "question": "the interview question",
    "ideal_answer": "a comprehensive ideal answer"
  }
]

Return ONLY the JSON array, no additional text."""

print("Sending request to Gemini...")
response = model.generate_content(prompt)

print("\n" + "="*60)
print("RAW RESPONSE:")
print("="*60)
print(response.text)
print("="*60)
