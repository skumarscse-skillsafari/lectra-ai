import requests
import json
from typing import Dict, List
import re
import numpy as np
import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# --- Simple, local NLP helpers (no NLTK required) ----------------------------

def sent_tokenize(text: str) -> List[str]:
  """Very simple sentence splitter that doesn't depend on NLTK data."""
  return [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]


def word_tokenize(text: str) -> List[str]:
  """Very simple word tokenizer."""
  return re.findall(r"\b\w+\b", text)


# Minimal English stopword list (can be extended)
DEFAULT_STOPWORDS = {
  "the", "a", "an", "and", "or", "but", "if", "then", "than",
  "is", "am", "are", "was", "were", "be", "been", "being",
  "of", "in", "on", "for", "to", "from", "by", "with", "about",
  "as", "at", "this", "that", "these", "those",
  "i", "you", "he", "she", "it", "we", "they", "them", "their",
  "our", "your", "my", "mine", "yours", "his", "hers", "its",
  "do", "does", "did", "doing",
  "have", "has", "had", "having",
}

class NLPAnalyzer:
    """Analyzes transcript for teaching quality, subject competency, Bloom's taxonomy, and GAPE 4.0"""
    
    def __init__(self, gemini_api_key: str = None, model: str = None):
        # Configure Gemini API
        self.gemini_api_key = gemini_api_key or os.getenv("GEMINI_API_KEY")
        self.model_name = model or os.getenv("GEMINI_MODEL", "google/gemini-2.0-flash-exp:free")
        
        if not self.gemini_api_key:
            print("[WARNING] GEMINI_API_KEY not found in environment variables")
            print("[WARNING] LLM analysis will use fallback heuristics")
            self.gemini_client = None
        else:
            try:
                genai.configure(api_key=self.gemini_api_key)
                self.gemini_client = genai.GenerativeModel(self.model_name)
                print(f"[OK] Gemini API configured with model: {self.model_name}")
            except Exception as e:
                print(f"[WARNING] Gemini API configuration error: {e}")
                self.gemini_client = None
        
        # Local stopword set (no external downloads)
        self.stop_words = DEFAULT_STOPWORDS
    
    def analyze_teaching_quality(self, transcript: str) -> Dict:
        """Analyze teaching quality (25%)"""
        sentences = sent_tokenize(transcript)
        
        # Structure analysis
        has_intro = self._has_introduction(sentences[:5])
        has_summary = self._has_summary(sentences[-5:])
        structure_score = (has_intro + has_summary) * 5
        
        # Clarity analysis
        avg_sentence_length = np.mean([len(word_tokenize(s)) for s in sentences])
        clarity_score = 10 if 10 <= avg_sentence_length <= 25 else 6
        
        # Flow analysis
        transition_words = ["first", "second", "next", "then", "furthermore", "moreover", "additionally", "finally"]
        transitions = sum(1 for s in sentences for word in transition_words if word.lower() in s.lower())
        flow_score = min(10, (transitions / len(sentences)) * 20) if sentences else 5
        
        # Example usage
        example_indicators = ["for example", "for instance", "such as", "like", "consider", "imagine"]
        examples = sum(1 for s in sentences for indicator in example_indicators if indicator.lower() in s.lower())
        example_score = min(10, (examples / len(sentences)) * 15) if sentences else 5
        
        # Analogy usage
        analogy_indicators = ["similar to", "just like", "as if", "analogous", "compare", "metaphor"]
        analogies = sum(1 for s in sentences for indicator in analogy_indicators if indicator.lower() in s.lower())
        analogy_score = min(10, (analogies / len(sentences)) * 20) if sentences else 5
        
        # Question framing
        questions = sum(1 for s in sentences if '?' in s)
        question_score = min(10, (questions / len(sentences)) * 20) if sentences else 5
        
        # Use LLM for deeper analysis
        llm_analysis = self._llm_analyze_teaching_quality(transcript)
        
        # Combine scores
        teaching_score = (
            structure_score * 0.2 +
            clarity_score * 0.15 +
            flow_score * 0.15 +
            example_score * 0.15 +
            analogy_score * 0.15 +
            question_score * 0.1 +
            llm_analysis.get("score", 5) * 0.1
        )
        
        return {
            "score": round(teaching_score, 2),
            "features": {
                "structure": structure_score,
                "clarity": clarity_score,
                "flow": flow_score,
                "examples": example_score,
                "analogies": analogy_score,
                "questions": question_score,
                "llm_analysis": llm_analysis
            },
            "strengths": llm_analysis.get("strengths", []),
            "weaknesses": llm_analysis.get("weaknesses", [])
        }
    
    def analyze_subject_competency(self, transcript: str, subject: str) -> Dict:
        """Analyze subject competency (20%)"""
        # Use LLM for accuracy and error detection
        llm_analysis = self._llm_analyze_competency(transcript, subject)
        
        # Basic heuristics
        technical_terms = self._extract_technical_terms(transcript)
        term_density = len(technical_terms) / len(word_tokenize(transcript)) if transcript else 0
        
        # Consistency check (repeated concepts)
        sentences = sent_tokenize(transcript)
        concept_consistency = self._check_concept_consistency(sentences)
        
        competency_score = (
            llm_analysis.get("accuracy_score", 5) * 0.6 +
            llm_analysis.get("completeness_score", 5) * 0.2 +
            min(10, term_density * 100) * 0.1 +
            concept_consistency * 0.1
        )
        
        return {
            "score": round(competency_score, 2),
            "features": {
                "technical_term_density": round(term_density, 3),
                "concept_consistency": round(concept_consistency, 2),
                "llm_analysis": llm_analysis
            },
            "errors": llm_analysis.get("errors", []),
            "missing_concepts": llm_analysis.get("missing_concepts", [])
        }
    
    def analyze_blooms_taxonomy(self, transcript: str) -> Dict:
        """Analyze Bloom's taxonomy levels (15%)"""
        sentences = sent_tokenize(transcript)
        
        # Classify each sentence
        bloom_levels = {
            "remember": 0,
            "understand": 0,
            "apply": 0,
            "analyze": 0,
            "evaluate": 0,
            "create": 0
        }
        
        for sentence in sentences:
            level = self._classify_bloom_level(sentence)
            bloom_levels[level] += 1
        
        total = sum(bloom_levels.values())
        if total == 0:
            distribution = {k: 0 for k in bloom_levels.keys()}
        else:
            distribution = {k: round((v / total) * 100, 2) for k, v in bloom_levels.items()}
        
        # Calculate higher-order ratio
        higher_order = distribution["analyze"] + distribution["evaluate"] + distribution["create"]
        
        # Score based on balance and higher-order thinking
        balance_score = 10 - abs(20 - distribution["remember"]) * 0.2  # Not too recall-heavy
        higher_order_score = min(10, higher_order / 3)  # At least 30% higher-order
        
        blooms_score = (balance_score * 0.4 + higher_order_score * 0.6)
        
        return {
            "score": round(blooms_score, 2),
            "distribution": distribution,
            "higher_order_ratio": round(higher_order, 2),
            "total_sentences": total
        }
    
    def analyze_gape_4_0(self, transcript: str, level: str) -> Dict:
        """Analyze GAPE 4.0 pedagogy (15%)"""
        sentences = sent_tokenize(transcript)
        
        # Student-centric indicators
        student_centric = ["you", "your", "students", "learners", "class", "we", "us", "our"]
        student_mentions = sum(1 for s in sentences for word in student_centric if word.lower() in s.lower())
        student_centric_score = min(10, (student_mentions / len(sentences)) * 10) if sentences else 5
        
        # Outcome-based indicators
        outcome_indicators = ["will learn", "will understand", "will be able to", "objective", "goal", "outcome"]
        outcomes = sum(1 for s in sentences for indicator in outcome_indicators if indicator.lower() in s.lower())
        outcome_score = min(10, (outcomes / len(sentences)) * 15) if sentences else 5
        
        # Engagement indicators
        engagement_indicators = ["think", "consider", "discuss", "question", "explore", "discover"]
        engagement = sum(1 for s in sentences for indicator in engagement_indicators if indicator.lower() in s.lower())
        engagement_score = min(10, (engagement / len(sentences)) * 12) if sentences else 5
        
        # Industry relevance
        industry_indicators = ["industry", "real-world", "practical", "application", "workplace", "professional"]
        industry = sum(1 for s in sentences for indicator in industry_indicators if indicator.lower() in s.lower())
        industry_score = min(10, (industry / len(sentences)) * 20) if sentences else 5
        
        # Use LLM for deeper analysis
        llm_analysis = self._llm_analyze_gape(transcript, level)
        
        gape_score = (
            student_centric_score * 0.25 +
            outcome_score * 0.25 +
            engagement_score * 0.25 +
            industry_score * 0.15 +
            llm_analysis.get("score", 5) * 0.1
        )
        
        return {
            "score": round(gape_score, 2),
            "features": {
                "student_centric": student_centric_score,
                "outcome_based": outcome_score,
                "engagement": engagement_score,
                "industry_relevance": industry_score,
                "llm_analysis": llm_analysis
            },
            "feedback": llm_analysis.get("feedback", [])
        }
    
    def _has_introduction(self, sentences: List[str]) -> bool:
        """Check if introduction is present"""
        intro_indicators = ["introduce", "today", "we will", "this lesson", "topic", "subject"]
        return any(indicator.lower() in " ".join(sentences).lower() for indicator in intro_indicators)
    
    def _has_summary(self, sentences: List[str]) -> bool:
        """Check if summary/conclusion is present"""
        summary_indicators = ["summary", "conclusion", "to summarize", "in conclusion", "recap", "key points"]
        return any(indicator.lower() in " ".join(sentences).lower() for indicator in summary_indicators)
    
    def _extract_technical_terms(self, text: str) -> List[str]:
        """Extract technical terms (capitalized words, domain-specific)"""
        words = word_tokenize(text)
        # Simple heuristic: words that are capitalized or longer than 6 chars
        technical = [w for w in words if len(w) > 6 and w.lower() not in self.stop_words]
        return technical
    
    def _check_concept_consistency(self, sentences: List[str]) -> float:
        """Check if concepts are consistently explained"""
        # Simple heuristic: check for repeated key terms
        all_words = [w.lower() for s in sentences for w in word_tokenize(s) if w.lower() not in self.stop_words]
        if not all_words:
            return 5.0
        
        word_freq = {}
        for word in all_words:
            word_freq[word] = word_freq.get(word, 0) + 1
        
        # If key terms are repeated (indicating consistency), score higher
        repeated_terms = sum(1 for count in word_freq.values() if count > 2)
        consistency_score = min(10, (repeated_terms / len(set(all_words))) * 20) if all_words else 5
        
        return consistency_score
    
    def _classify_bloom_level(self, sentence: str) -> str:
        """Classify sentence into Bloom's taxonomy level"""
        sentence_lower = sentence.lower()
        
        # Remember
        remember_words = ["define", "list", "name", "recall", "identify", "memorize"]
        if any(word in sentence_lower for word in remember_words):
            return "remember"
        
        # Understand
        understand_words = ["explain", "describe", "summarize", "interpret", "classify", "compare"]
        if any(word in sentence_lower for word in understand_words):
            return "understand"
        
        # Apply
        apply_words = ["apply", "solve", "use", "demonstrate", "calculate", "implement"]
        if any(word in sentence_lower for word in apply_words):
            return "apply"
        
        # Analyze
        analyze_words = ["analyze", "examine", "compare", "contrast", "investigate", "differentiate"]
        if any(word in sentence_lower for word in analyze_words):
            return "analyze"
        
        # Evaluate
        evaluate_words = ["evaluate", "judge", "critique", "assess", "justify", "defend"]
        if any(word in sentence_lower for word in evaluate_words):
            return "evaluate"
        
        # Create
        create_words = ["create", "design", "construct", "develop", "formulate", "invent"]
        if any(word in sentence_lower for word in create_words):
            return "create"
        
        # Default to understand if no clear indicator
        return "understand"
    
    def _llm_analyze_teaching_quality(self, transcript: str) -> Dict:
        """Use LLM to analyze teaching quality"""
        prompt = f"""Analyze this teaching transcript for teaching quality. Rate on a scale of 0-10 and provide strengths and weaknesses.

Transcript: {transcript[:2000]}

Respond in JSON format:
{{
    "score": <0-10>,
    "strengths": ["strength1", "strength2"],
    "weaknesses": ["weakness1", "weakness2"]
}}"""
        
        try:
            response = self._call_gemini(prompt)
            return self._parse_llm_response(response, default_score=5)
        except:
            return {"score": 5, "strengths": [], "weaknesses": []}
    
    def _llm_analyze_competency(self, transcript: str, subject: str) -> Dict:
        """Use LLM to analyze subject competency"""
        prompt = f"""Analyze this teaching transcript for subject competency in {subject}. Check for accuracy, errors, and missing concepts.

Transcript: {transcript[:2000]}

Respond in JSON format:
{{
    "accuracy_score": <0-10>,
    "completeness_score": <0-10>,
    "errors": ["error1", "error2"],
    "missing_concepts": ["concept1", "concept2"]
}}"""
        
        try:
            response = self._call_gemini(prompt)
            return self._parse_llm_response(response, default_score=5)
        except:
            return {"accuracy_score": 5, "completeness_score": 5, "errors": [], "missing_concepts": []}
    
    def _llm_analyze_gape(self, transcript: str, level: str) -> Dict:
        """Use LLM to analyze GAPE 4.0 pedagogy"""
        prompt = f"""Analyze this teaching transcript for GAPE 4.0 pedagogy standards (student-centric, outcome-based, engagement, ethics) for {level} level.

Transcript: {transcript[:2000]}

Respond in JSON format:
{{
    "score": <0-10>,
    "feedback": ["feedback1", "feedback2"]
}}"""
        
        try:
            response = self._call_gemini(prompt)
            return self._parse_llm_response(response, default_score=5)
        except:
            return {"score": 5, "feedback": []}
    
    def _call_gemini(self, prompt: str) -> str:
        """Call Google Gemini API"""
        if not self.gemini_client:
            return ""
        
        try:
            response = self.gemini_client.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.3,
                    "top_p": 0.95,
                    "top_k": 40,
                    "max_output_tokens": 1024,
                }
            )
            
            if response and response.text:
                return response.text.strip()
            return ""
        except Exception as e:
            print(f"[WARNING] Gemini API error: {e}")
            return ""
    
    def _parse_llm_response(self, response: str, default_score: int = 5) -> Dict:
        """Parse LLM JSON response"""
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{[^}]+\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return {"score": default_score}
        except:
            return {"score": default_score}

