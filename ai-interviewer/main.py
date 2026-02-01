"""
AI Interviewer - FastAPI Application
Main API server with endpoints for interview workflow
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import os
import tempfile
import logging
from dotenv import load_dotenv

# Import our modules
from stt import get_stt_instance
from question_engine import get_question_engine
from nlp_evaluator import get_nlp_evaluator
from scorer import calculate_final_score
from feedback import get_feedback_generator
from report import ReportGenerator

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Interviewer API",
    description="NLP-based interview evaluation system",
    version="1.0.0"
)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for interview sessions
interview_sessions: Dict[str, Dict] = {}
session_counter = 0


# Pydantic models for request/response
class QuestionRequest(BaseModel):
    job_role: str
    experience: str
    num_questions: int = 5


class QuestionResponse(BaseModel):
    session_id: str
    questions: List[Dict]


class EvaluationResponse(BaseModel):
    question_id: int
    transcript: str
    nlp_metrics: Dict
    score_data: Dict
    feedback: str


@app.on_event("startup")
async def startup_event():
    """Initialize models on startup"""
    logger.info("Starting AI Interviewer API...")
    logger.info("Initializing NLP models (this may take a moment)...")
    
    # Pre-load models
    try:
        get_nlp_evaluator()
        logger.info("✓ NLP Evaluator loaded")
    except Exception as e:
        logger.error(f"Failed to load NLP Evaluator: {e}")
    
    logger.info("API ready!")


@app.get("/")
async def root():
    """API health check"""
    return {
        "message": "AI Interviewer API is running",
        "version": "1.0.0",
        "endpoints": {
            "generate_questions": "POST /generate-questions",
            "evaluate_answer": "POST /evaluate-answer",
            "final_report": "GET /final-report/{session_id}"
        }
    }


@app.post("/generate-questions", response_model=QuestionResponse)
async def generate_questions(request: QuestionRequest):
    """
    Generate interview questions based on job role and experience
    
    Args:
        request: QuestionRequest with job_role, experience, num_questions
        
    Returns:
        Session ID and list of questions with ideal answers
    """
    global session_counter
    
    try:
        logger.info(f"Generating questions for {request.job_role} ({request.experience})")
        
        # Generate questions using LLM
        question_engine = get_question_engine()
        questions = question_engine.generate_questions(
            job_role=request.job_role,
            experience=request.experience,
            num_questions=request.num_questions
        )
        
        # Create new session
        session_counter += 1
        session_id = f"session_{session_counter}"
        
        interview_sessions[session_id] = {
            "job_role": request.job_role,
            "experience": request.experience,
            "questions": questions,
            "answers": []
        }
        
        logger.info(f"Created session {session_id} with {len(questions)} questions")
        
        return QuestionResponse(
            session_id=session_id,
            questions=questions
        )
        
    except Exception as e:
        logger.error(f"Error generating questions: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/evaluate-answer", response_model=EvaluationResponse)
async def evaluate_answer(
    session_id: str,
    question_id: int,
    audio: UploadFile = File(...)
):
    """
    Evaluate an answer: transcribe audio + NLP evaluation + feedback
    
    Args:
        session_id: Interview session ID
        question_id: Question number (1-indexed)
        audio: Audio file (WAV, MP3, etc.)
        
    Returns:
        Transcript, NLP metrics, score, and feedback
    """
    try:
        # Validate session
        if session_id not in interview_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = interview_sessions[session_id]
        
        # Validate question ID
        questions = session["questions"]
        question_obj = next((q for q in questions if q["id"] == question_id), None)
        if not question_obj:
            raise HTTPException(status_code=404, detail="Question not found")
        
        logger.info(f"Evaluating answer for session {session_id}, question {question_id}")
        
        # Save uploaded audio to temp file (browser sends WebM format)
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp_audio:
                content = await audio.read()
                logger.info(f"Received audio content: {len(content)} bytes")
                temp_audio.write(content)
                temp_audio_path = temp_audio.name
            logger.info(f"Audio saved to: {temp_audio_path}")
        except Exception as e:
            logger.error(f"Error saving audio file: {e}", exc_info=True)
            raise HTTPException(status_code=500, detail=f"Failed to save audio: {str(e)}")
        
        try:
            # 1. Transcribe audio using Whisper
            logger.info("Transcribing audio...")
            logger.info(f"Audio file path: {temp_audio_path}")
            logger.info(f"Audio file exists: {os.path.exists(temp_audio_path)}")
            if os.path.exists(temp_audio_path):
                logger.info(f"Audio file size: {os.path.getsize(temp_audio_path)} bytes")
            
            try:
                stt = get_stt_instance(os.getenv("WHISPER_MODEL", "base"))
                transcription = stt.transcribe(temp_audio_path)
                transcript = transcription["text"]
                logger.info(f"Transcript: {transcript[:100] if transcript else 'EMPTY'}...")
            except Exception as e:
                logger.error(f"Whisper transcription error: {e}", exc_info=True)
                raise HTTPException(status_code=500, detail=f"Transcription failed: {str(e)}")
            
            # 2. Evaluate using NLP
            logger.info("Running NLP evaluation...")
            evaluator = get_nlp_evaluator()
            nlp_metrics = evaluator.evaluate_answer(
                user_answer=transcript,
                ideal_answer=question_obj["ideal_answer"]
            )
            logger.info(f"NLP metrics calculated: {nlp_metrics}")
            
            # 3. Calculate score
            logger.info("Calculating score...")
            score_data = calculate_final_score(nlp_metrics)
            logger.info(f"Score calculated: {score_data}")
            
            # 4. Generate feedback using LLM
            logger.info("Generating feedback...")
            feedback_gen = get_feedback_generator()
            feedback = feedback_gen.generate_feedback(
                question=question_obj["question"],
                score_data=score_data,
                nlp_metrics=nlp_metrics
            )
            logger.info("Feedback generated successfully")
            
            # Store answer data
            answer_data = {
                "question_id": question_id,
                "question": question_obj["question"],
                "transcript": transcript,
                "nlp_metrics": nlp_metrics,
                "score_data": score_data,
                "feedback": feedback
            }
            session["answers"].append(answer_data)
            
            logger.info(f"Answer evaluated: {score_data['final_score']:.1f}/100")
            
            return EvaluationResponse(
                question_id=question_id,
                transcript=transcript,
                nlp_metrics=nlp_metrics,
                score_data=score_data,
                feedback=feedback
            )
            
        finally:
            # Clean up temp file
            if os.path.exists(temp_audio_path):
                os.unlink(temp_audio_path)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error evaluating answer: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Evaluation error: {str(e)}")


@app.get("/final-report/{session_id}")
async def get_final_report(session_id: str, format: str = "json"):
    """
    Generate final interview report
    
    Args:
        session_id: Interview session ID
        format: Response format ("json" or "text")
        
    Returns:
        Complete interview report with recommendations
    """
    try:
        # Validate session
        if session_id not in interview_sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = interview_sessions[session_id]
        
        if not session["answers"]:
            raise HTTPException(
                status_code=400, 
                detail="No answers evaluated yet"
            )
        
        logger.info(f"Generating final report for session {session_id}")
        
        # Generate report
        report = ReportGenerator.generate_report(
            job_role=session["job_role"],
            experience=session["experience"],
            answers_data=session["answers"]
        )
        
        # Return in requested format
        if format == "text":
            text_report = ReportGenerator.format_report_text(report)
            return JSONResponse(content={"report": text_report})
        else:
            return report
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/sessions")
async def list_sessions():
    """List all interview sessions"""
    return {
        "sessions": [
            {
                "session_id": sid,
                "job_role": data["job_role"],
                "experience": data["experience"],
                "questions_count": len(data["questions"]),
                "answers_count": len(data["answers"])
            }
            for sid, data in interview_sessions.items()
        ]
    }


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    
    logger.info(f"Starting server on {host}:{port}")
    uvicorn.run(app, host=host, port=port)
