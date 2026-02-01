# AI Interviewer - NLP-Based Interview Evaluation System

A complete, end-to-end AI interviewer prototype that uses **real NLP techniques** (not just LLMs) for answer evaluation. This system combines speech-to-text, semantic analysis, and LLM-generated feedback to create an intelligent interview experience.

## 🎯 Features

- **Speech-to-Text**: OpenAI Whisper for accurate audio transcription
- **Real NLP Evaluation**:
  - Semantic similarity using sentence-transformers (all-MiniLM-L6-v2)
  - Keyword/concept coverage using spaCy
  - Communication quality analysis (filler words, sentence structure)
- **LLM Integration** (for questions and feedback only, NOT scoring):
  - Dynamic question generation based on job role and experience
  - Human-readable feedback based on NLP scores
- **Comprehensive Reporting**: Overall performance analysis with hiring recommendations

## 🏗️ Architecture

```
Backend: Python + FastAPI
NLP: sentence-transformers, spaCy, Whisper
LLM: Google Gemini 2.0 Flash
Storage: In-memory (no database)
```

## 📋 Prerequisites

- Python 3.8 or higher
- Google AI API key (free at https://makersuite.google.com/app/apikey)
- Microphone or audio files for testing

## 🚀 Setup Instructions

### 1. Clone or Navigate to Project Directory

```bash
cd ai-interviewer
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Download spaCy Model

```bash
python -m spacy download en_core_web_sm
```

### 5. Configure Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and add your Google AI API key:

```
GEMINI_API_KEY=your-api-key-here
WHISPER_MODEL=base
HOST=0.0.0.0
PORT=8000
```

## 🎮 Running the Application

### Start the Server

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### API Documentation

Once running, visit:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## 📡 API Endpoints

### 1. Generate Interview Questions

**POST** `/generate-questions`

Generate questions based on job role and experience level.

**Request:**

```json
{
  "job_role": "Python Developer",
  "experience": "mid-level",
  "num_questions": 5
}
```

**Response:**

```json
{
  "session_id": "session_1",
  "questions": [
    {
      "id": 1,
      "question": "What is the difference between a list and a tuple in Python?",
      "ideal_answer": "Lists are mutable sequences while tuples are immutable..."
    }
  ]
}
```

**Example curl:**

```bash
curl -X POST "http://localhost:8000/generate-questions" \
  -H "Content-Type: application/json" \
  -d '{
    "job_role": "Python Developer",
    "experience": "mid-level",
    "num_questions": 3
  }'
```

### 2. Evaluate Answer

**POST** `/evaluate-answer`

Transcribe audio and evaluate answer using NLP.

**Parameters:**

- `session_id`: Session ID from question generation
- `question_id`: Question number (1-indexed)
- `audio`: Audio file (WAV, MP3, etc.)

**Response:**

```json
{
  "question_id": 1,
  "transcript": "A list is mutable and a tuple is immutable...",
  "nlp_metrics": {
    "semantic_similarity": 0.85,
    "keyword_coverage": 0.75,
    "communication_quality": 0.80
  },
  "score_data": {
    "final_score": 80.5,
    "grade": "B",
    "breakdown": {...}
  },
  "feedback": "Your answer demonstrated strong understanding..."
}
```

**Example curl:**

```bash
curl -X POST "http://localhost:8000/evaluate-answer?session_id=session_1&question_id=1" \
  -F "audio=@answer.wav"
```

### 3. Get Final Report

**GET** `/final-report/{session_id}`

Generate overall interview performance report.

**Parameters:**

- `session_id`: Session ID
- `format`: "json" or "text" (optional, default: "json")

**Response:**

```json
{
  "interview_metadata": {
    "job_role": "Python Developer",
    "experience_level": "mid-level",
    "total_questions": 5
  },
  "overall_performance": {
    "average_score": 78.5,
    "grade": "C",
    "recommendation": "Hire"
  },
  "strengths": ["Strong understanding of concepts"],
  "areas_for_improvement": ["Reduce filler words"]
}
```

**Example curl:**

```bash
curl "http://localhost:8000/final-report/session_1"
```

## 🧪 Testing the System

### Quick Test with Sample Audio

1. Record a short answer (or use text-to-speech to create a WAV file)
2. Generate questions:
   ```bash
   curl -X POST "http://localhost:8000/generate-questions" \
     -H "Content-Type: application/json" \
     -d '{"job_role": "Python Developer", "experience": "junior", "num_questions": 2}'
   ```
3. Note the `session_id` from the response
4. Evaluate your answer:
   ```bash
   curl -X POST "http://localhost:8000/evaluate-answer?session_id=session_1&question_id=1" \
     -F "audio=@your_answer.wav"
   ```
5. Get final report:
   ```bash
   curl "http://localhost:8000/final-report/session_1"
   ```

## 🔍 How It Works

### NLP Evaluation Pipeline

1. **Speech-to-Text**: Whisper transcribes audio to text
2. **Semantic Similarity**: sentence-transformers computes embedding similarity (40% weight)
3. **Keyword Coverage**: spaCy extracts and matches key concepts (30% weight)
4. **Communication Quality**: Analyzes filler words and sentence structure (30% weight)
5. **Scoring**: Weighted formula combines metrics into final score (0-100)
6. **Feedback**: LLM generates human-readable feedback from scores

### Important: LLM Usage

- ✅ **LLM is used for**: Question generation, human-readable feedback
- ❌ **LLM is NOT used for**: Scoring, evaluation, or answer analysis
- 🎯 **All scoring is done using real NLP techniques**

## 📊 Scoring Breakdown

| Metric                | Weight | Description                                   |
| --------------------- | ------ | --------------------------------------------- |
| Semantic Similarity   | 40%    | How close the answer is to the ideal response |
| Keyword Coverage      | 30%    | Percentage of key concepts mentioned          |
| Communication Quality | 30%    | Fluency, clarity, minimal filler words        |

**Final Score = (Semantic × 0.4 + Keywords × 0.3 + Communication × 0.3) × 100**

## 🛠️ Project Structure

```
ai-interviewer/
├── main.py                 # FastAPI application
├── stt.py                  # Whisper speech-to-text
├── question_engine.py      # LLM question generator
├── nlp_evaluator.py        # NLP evaluation engine
├── scorer.py               # Weighted scoring formula
├── feedback.py             # LLM feedback generator
├── report.py               # Interview report generator
├── requirements.txt        # Python dependencies
├── .env.example            # Environment template
└── README.md               # This file
```

## 🐛 Troubleshooting

### Models Not Loading

If you get errors about missing models:

```bash
# spaCy model
python -m spacy download en_core_web_sm

# Whisper will auto-download on first use
# sentence-transformers will auto-download on first use
```

### API Key Issues

Make sure your `.env` file has the correct Google AI API key:

```
GEMINI_API_KEY=your-api-key-here
```

Get your free API key at: https://makersuite.google.com/app/apikey

### Audio Format Issues

Whisper supports most audio formats (WAV, MP3, M4A, etc.). If you have issues:

- Convert to WAV format
- Ensure sample rate is at least 16kHz
- Keep files under 25MB

## 📝 Example Workflow

```python
# 1. Generate questions
POST /generate-questions
{
  "job_role": "Python Developer",
  "experience": "mid-level",
  "num_questions": 3
}
# Returns: session_id = "session_1"

# 2. Answer each question (with audio file)
POST /evaluate-answer?session_id=session_1&question_id=1
File: answer1.wav
# Returns: transcript, scores, feedback

POST /evaluate-answer?session_id=session_1&question_id=2
File: answer2.wav

POST /evaluate-answer?session_id=session_1&question_id=3
File: answer3.wav

# 3. Get final report
GET /final-report/session_1
# Returns: overall performance, recommendation
```

## 🎓 Key Concepts

- **Semantic Similarity**: Uses neural embeddings to measure meaning similarity
- **Keyword Extraction**: spaCy's NLP pipeline identifies important terms
- **Communication Analysis**: Rule-based detection of filler words and sentence patterns
- **Weighted Scoring**: Transparent, explainable scoring formula

## 🚀 Future Enhancements

- Add frontend with live microphone recording
- Support multiple languages
- Add custom scoring weights per question
- Export reports as PDF
- Add user authentication
- Persistent storage (database)

## 📄 License

This is a prototype for demonstration purposes.

## 🤝 Contributing

This is a demo project. Feel free to fork and extend!

---

**Built with ❤️ using Python, FastAPI, and real NLP**
