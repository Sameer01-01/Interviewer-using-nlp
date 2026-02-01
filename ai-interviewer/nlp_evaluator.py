"""
NLP Evaluator Module
Real NLP-based evaluation using sentence-transformers and spaCy
NO LLM usage for scoring - only traditional NLP techniques
"""

from sentence_transformers import SentenceTransformer, util
import spacy
from typing import Dict, List, Tuple
import re
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NLPEvaluator:
    """NLP-based answer evaluation using embeddings and linguistic analysis"""
    
    # Filler words to detect
    FILLER_WORDS = [
        "um", "uh", "like", "you know", "sort of", "kind of",
        "i mean", "actually", "basically", "literally", "right",
        "okay", "so", "well", "yeah", "hmm", "er", "ah"
    ]
    
    def __init__(self):
        """Initialize NLP models"""
        logger.info("Initializing NLP Evaluator...")
        
        # Load sentence transformer for semantic similarity
        logger.info("Loading sentence-transformers model...")
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        # Load spaCy for linguistic analysis
        logger.info("Loading spaCy model...")
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Downloading...")
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
            self.nlp = spacy.load("en_core_web_sm")
        
        logger.info("NLP Evaluator initialized successfully")
    
    def evaluate_semantic_similarity(
        self, 
        user_answer: str, 
        ideal_answer: str
    ) -> float:
        """
        Calculate semantic similarity using sentence embeddings
        
        Args:
            user_answer: User's response
            ideal_answer: Expected/ideal answer
            
        Returns:
            Similarity score (0-1)
        """
        # Generate embeddings
        user_embedding = self.embedding_model.encode(user_answer, convert_to_tensor=True)
        ideal_embedding = self.embedding_model.encode(ideal_answer, convert_to_tensor=True)
        
        # Calculate cosine similarity
        similarity = util.cos_sim(user_embedding, ideal_embedding).item()
        
        # Ensure score is between 0 and 1
        similarity = max(0.0, min(1.0, similarity))
        
        logger.info(f"Semantic similarity: {similarity:.3f}")
        return similarity
    
    def evaluate_keyword_coverage(
        self, 
        user_answer: str, 
        ideal_answer: str
    ) -> Tuple[float, Dict]:
        """
        Evaluate keyword/concept coverage using spaCy
        
        Args:
            user_answer: User's response
            ideal_answer: Expected answer
            
        Returns:
            Tuple of (coverage_score, details_dict)
        """
        # Process both answers with spaCy
        user_doc = self.nlp(user_answer.lower())
        ideal_doc = self.nlp(ideal_answer.lower())
        
        # Extract key concepts from ideal answer
        ideal_keywords = set()
        
        # Named entities
        ideal_keywords.update([ent.text for ent in ideal_doc.ents])
        
        # Important nouns and proper nouns
        ideal_keywords.update([
            token.lemma_ for token in ideal_doc 
            if token.pos_ in ["NOUN", "PROPN"] and not token.is_stop
        ])
        
        # Verbs (actions)
        ideal_keywords.update([
            token.lemma_ for token in ideal_doc 
            if token.pos_ == "VERB" and not token.is_stop
        ])
        
        # Extract keywords from user answer
        user_keywords = set()
        user_keywords.update([ent.text for ent in user_doc.ents])
        user_keywords.update([
            token.lemma_ for token in user_doc 
            if token.pos_ in ["NOUN", "PROPN", "VERB"] and not token.is_stop
        ])
        
        # Calculate coverage
        if len(ideal_keywords) == 0:
            coverage = 1.0  # No keywords to match
        else:
            matched = ideal_keywords.intersection(user_keywords)
            coverage = len(matched) / len(ideal_keywords)
        
        details = {
            "ideal_keywords": list(ideal_keywords),
            "user_keywords": list(user_keywords),
            "matched_keywords": list(ideal_keywords.intersection(user_keywords)),
            "coverage_ratio": f"{len(ideal_keywords.intersection(user_keywords))}/{len(ideal_keywords)}"
        }
        
        logger.info(f"Keyword coverage: {coverage:.3f} ({details['coverage_ratio']})")
        return coverage, details
    
    def evaluate_communication_quality(self, user_answer: str) -> Dict[str, float]:
        """
        Evaluate communication quality (fluency, clarity)
        
        Args:
            user_answer: User's response
            
        Returns:
            Dict with quality metrics
        """
        # Process with spaCy
        doc = self.nlp(user_answer)
        
        # 1. Filler word detection
        text_lower = user_answer.lower()
        filler_count = sum(
            len(re.findall(r'\b' + re.escape(filler) + r'\b', text_lower))
            for filler in self.FILLER_WORDS
        )
        
        word_count = len([token for token in doc if not token.is_punct])
        filler_ratio = filler_count / max(word_count, 1)
        
        # Penalize high filler ratio (inverse score)
        filler_score = max(0.0, 1.0 - (filler_ratio * 5))  # 20% fillers = 0 score
        
        # 2. Sentence structure analysis
        sentences = list(doc.sents)
        num_sentences = len(sentences)
        
        if num_sentences == 0:
            sentence_score = 0.0
            avg_sentence_length = 0
        else:
            # Average sentence length (words)
            sentence_lengths = [
                len([token for token in sent if not token.is_punct])
                for sent in sentences
            ]
            avg_sentence_length = sum(sentence_lengths) / num_sentences
            
            # Optimal sentence length: 15-25 words
            # Too short or too long reduces score
            if 15 <= avg_sentence_length <= 25:
                sentence_score = 1.0
            elif avg_sentence_length < 15:
                sentence_score = max(0.5, avg_sentence_length / 15)
            else:  # > 25
                sentence_score = max(0.5, 1.0 - ((avg_sentence_length - 25) / 50))
        
        # 3. Overall fluency (combination)
        fluency_score = (filler_score * 0.6 + sentence_score * 0.4)
        
        metrics = {
            "fluency_score": fluency_score,
            "filler_word_count": filler_count,
            "filler_ratio": filler_ratio,
            "avg_sentence_length": avg_sentence_length,
            "num_sentences": num_sentences,
            "word_count": word_count
        }
        
        logger.info(f"Communication quality: {fluency_score:.3f}")
        return metrics
    
    def evaluate_answer(
        self, 
        user_answer: str, 
        ideal_answer: str
    ) -> Dict:
        """
        Complete NLP evaluation of an answer
        
        Args:
            user_answer: User's response
            ideal_answer: Expected answer
            
        Returns:
            Dict with all evaluation metrics
        """
        logger.info("Starting NLP evaluation...")
        
        # 1. Semantic similarity
        semantic_score = self.evaluate_semantic_similarity(user_answer, ideal_answer)
        
        # 2. Keyword coverage
        keyword_score, keyword_details = self.evaluate_keyword_coverage(
            user_answer, ideal_answer
        )
        
        # 3. Communication quality
        comm_metrics = self.evaluate_communication_quality(user_answer)
        
        return {
            "semantic_similarity": semantic_score,
            "keyword_coverage": keyword_score,
            "keyword_details": keyword_details,
            "communication_quality": comm_metrics["fluency_score"],
            "communication_details": comm_metrics
        }


# Global instance
_nlp_evaluator: NLPEvaluator = None


def get_nlp_evaluator() -> NLPEvaluator:
    """Get or create NLP evaluator instance (singleton)"""
    global _nlp_evaluator
    if _nlp_evaluator is None:
        _nlp_evaluator = NLPEvaluator()
    return _nlp_evaluator


if __name__ == "__main__":
    # Test the evaluator
    evaluator = NLPEvaluator()
    
    test_user = "Python is a high-level programming language. Um, it's used for, like, web development and data science."
    test_ideal = "Python is a high-level, interpreted programming language known for its simplicity and versatility in web development, data science, and automation."
    
    results = evaluator.evaluate_answer(test_user, test_ideal)
    print("\nTest Results:")
    print(f"Semantic Similarity: {results['semantic_similarity']:.3f}")
    print(f"Keyword Coverage: {results['keyword_coverage']:.3f}")
    print(f"Communication Quality: {results['communication_quality']:.3f}")
