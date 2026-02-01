"""
Report Generator Module
Creates final interview performance report
"""

from typing import List, Dict
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generate comprehensive interview reports"""
    
    @staticmethod
    def generate_report(
        job_role: str,
        experience: str,
        answers_data: List[Dict]
    ) -> Dict:
        """
        Generate final interview report
        
        Args:
            job_role: Job position
            experience: Experience level
            answers_data: List of answer evaluations with scores
            
        Returns:
            Complete interview report
        """
        logger.info("Generating final interview report...")
        
        if not answers_data:
            return {
                "error": "No answers to evaluate",
                "recommendation": "Incomplete Interview"
            }
        
        # Calculate statistics
        scores = [ans["score_data"]["final_score"] for ans in answers_data]
        avg_score = sum(scores) / len(scores)
        
        # Aggregate metrics
        semantic_scores = [ans["nlp_metrics"]["semantic_similarity"] for ans in answers_data]
        keyword_scores = [ans["nlp_metrics"]["keyword_coverage"] for ans in answers_data]
        comm_scores = [ans["nlp_metrics"]["communication_quality"] for ans in answers_data]
        
        avg_semantic = sum(semantic_scores) / len(semantic_scores)
        avg_keyword = sum(keyword_scores) / len(keyword_scores)
        avg_comm = sum(comm_scores) / len(comm_scores)
        
        # Identify strengths and weaknesses
        strengths = []
        weaknesses = []
        
        if avg_semantic >= 0.75:
            strengths.append("Strong understanding of concepts")
        elif avg_semantic < 0.60:
            weaknesses.append("Needs improvement in conceptual understanding")
        
        if avg_keyword >= 0.70:
            strengths.append("Good coverage of key topics")
        elif avg_keyword < 0.55:
            weaknesses.append("Missing important keywords and concepts")
        
        if avg_comm >= 0.75:
            strengths.append("Clear and fluent communication")
        elif avg_comm < 0.60:
            weaknesses.append("Communication could be more polished (reduce fillers, improve structure)")
        
        # Determine hiring recommendation
        recommendation = ReportGenerator._get_recommendation(avg_score)
        
        # Build report
        report = {
            "interview_metadata": {
                "job_role": job_role,
                "experience_level": experience,
                "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "total_questions": len(answers_data)
            },
            "overall_performance": {
                "average_score": round(avg_score, 2),
                "grade": ReportGenerator._get_grade(avg_score),
                "recommendation": recommendation
            },
            "metric_breakdown": {
                "semantic_similarity": {
                    "average": round(avg_semantic, 3),
                    "description": "How well answers matched expected content"
                },
                "keyword_coverage": {
                    "average": round(avg_keyword, 3),
                    "description": "Coverage of important concepts and terms"
                },
                "communication_quality": {
                    "average": round(avg_comm, 3),
                    "description": "Fluency, clarity, and professionalism"
                }
            },
            "strengths": strengths if strengths else ["Completed the interview"],
            "areas_for_improvement": weaknesses if weaknesses else ["Continue practicing"],
            "question_scores": [
                {
                    "question_id": ans["question_id"],
                    "question": ans["question"],
                    "score": ans["score_data"]["final_score"],
                    "grade": ans["score_data"]["grade"]
                }
                for ans in answers_data
            ]
        }
        
        logger.info(f"Report generated: {avg_score:.1f}/100 - {recommendation}")
        return report
    
    @staticmethod
    def _get_grade(score: float) -> str:
        """Convert score to letter grade"""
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
    
    @staticmethod
    def _get_recommendation(score: float) -> str:
        """Determine hiring recommendation"""
        if score >= 85:
            return "Strong Hire"
        elif score >= 75:
            return "Hire"
        elif score >= 60:
            return "Maybe"
        else:
            return "No Hire"
    
    @staticmethod
    def format_report_text(report: Dict) -> str:
        """
        Format report as readable text
        
        Args:
            report: Report dictionary
            
        Returns:
            Formatted text report
        """
        if "error" in report:
            return f"Error: {report['error']}"
        
        meta = report["interview_metadata"]
        perf = report["overall_performance"]
        metrics = report["metric_breakdown"]
        
        text = f"""
{'='*60}
INTERVIEW PERFORMANCE REPORT
{'='*60}

Position: {meta['job_role']} ({meta['experience_level']})
Date: {meta['date']}
Questions Answered: {meta['total_questions']}

{'='*60}
OVERALL PERFORMANCE
{'='*60}

Average Score: {perf['average_score']}/100 (Grade: {perf['grade']})
Recommendation: {perf['recommendation']}

{'='*60}
METRIC BREAKDOWN
{'='*60}

Semantic Similarity: {metrics['semantic_similarity']['average']:.3f}
  → {metrics['semantic_similarity']['description']}

Keyword Coverage: {metrics['keyword_coverage']['average']:.3f}
  → {metrics['keyword_coverage']['description']}

Communication Quality: {metrics['communication_quality']['average']:.3f}
  → {metrics['communication_quality']['description']}

{'='*60}
STRENGTHS
{'='*60}
"""
        for i, strength in enumerate(report['strengths'], 1):
            text += f"{i}. {strength}\n"
        
        text += f"\n{'='*60}\nAREAS FOR IMPROVEMENT\n{'='*60}\n"
        for i, weakness in enumerate(report['areas_for_improvement'], 1):
            text += f"{i}. {weakness}\n"
        
        text += f"\n{'='*60}\nQUESTION-BY-QUESTION SCORES\n{'='*60}\n"
        for q in report['question_scores']:
            text += f"\nQ{q['question_id']}: {q['question'][:60]}...\n"
            text += f"  Score: {q['score']}/100 (Grade: {q['grade']})\n"
        
        text += f"\n{'='*60}\n"
        
        return text


if __name__ == "__main__":
    # Test report generator
    test_data = [
        {
            "question_id": 1,
            "question": "What is Python?",
            "score_data": {"final_score": 85.0, "grade": "B"},
            "nlp_metrics": {
                "semantic_similarity": 0.85,
                "keyword_coverage": 0.80,
                "communication_quality": 0.90
            }
        },
        {
            "question_id": 2,
            "question": "Explain list comprehension",
            "score_data": {"final_score": 72.0, "grade": "C"},
            "nlp_metrics": {
                "semantic_similarity": 0.70,
                "keyword_coverage": 0.65,
                "communication_quality": 0.80
            }
        }
    ]
    
    report = ReportGenerator.generate_report(
        "Python Developer",
        "mid-level",
        test_data
    )
    
    print(ReportGenerator.format_report_text(report))
