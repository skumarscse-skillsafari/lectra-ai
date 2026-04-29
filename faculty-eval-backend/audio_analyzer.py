import librosa
import numpy as np
import re
from typing import Dict, List, Tuple
import soundfile as sf

class AudioAnalyzer:
    """Analyzes audio for communication and delivery metrics"""
    
    def __init__(self):
        self.filler_words = ["uh", "um", "like", "you know", "so", "well", "actually", "basically"]
    
    def analyze(self, audio_path: str, transcript: str) -> Dict:
        """Perform comprehensive audio analysis"""
        try:
            # Load audio
            y, sr = librosa.load(audio_path, sr=None)
            duration = len(y) / sr
            
            # Extract features
            features = {
                "pronunciation_clarity": self._analyze_pronunciation(y, sr),
                "fluency": self._analyze_fluency(y, sr, transcript),
                "speaking_pace": self._analyze_pace(transcript, duration),
                "volume_consistency": self._analyze_volume(y),
                "tone_variation": self._analyze_tone(y, sr),
                "filler_word_frequency": self._analyze_filler_words(transcript, duration),
                "language_proficiency": self._analyze_language(transcript)
            }
            
            # Calculate overall communication score (0-10)
            communication_score = self._calculate_communication_score(features)
            
            return {
                "score": communication_score,
                "features": features,
                "duration": duration,
                "issues": self._identify_issues(features),
                "suggestions": self._generate_suggestions(features)
            }
        except Exception as e:
            print(f"Audio analysis error: {e}")
            return {
                "score": 5.0,
                "features": {},
                "duration": 0,
                "issues": ["Audio analysis failed"],
                "suggestions": ["Ensure audio quality is clear"]
            }
    
    def _analyze_pronunciation(self, y: np.ndarray, sr: int) -> float:
        """Analyze pronunciation clarity using spectral features"""
        # Extract spectral centroid (brightness indicator)
        spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
        centroid_mean = np.mean(spectral_centroids)
        centroid_std = np.std(spectral_centroids)
        
        # Higher centroid with lower variance = clearer pronunciation
        clarity_score = min(10, (centroid_mean / 5000) * 5 + (1 / (1 + centroid_std / 1000)) * 5)
        return round(clarity_score, 2)
    
    def _analyze_fluency(self, y: np.ndarray, sr: int, transcript: str) -> float:
        """Analyze fluency based on pauses and speech continuity"""
        # Detect pauses (silence detection)
        frame_length = 2048
        hop_length = 512
        rms = librosa.feature.rms(y=y, frame_length=frame_length, hop_length=hop_length)[0]
        
        # Threshold for silence
        silence_threshold = np.percentile(rms, 20)
        pauses = np.sum(rms < silence_threshold)
        pause_ratio = pauses / len(rms)
        
        # Lower pause ratio = better fluency
        fluency_score = max(0, 10 - (pause_ratio * 20))
        return round(fluency_score, 2)
    
    def _analyze_pace(self, transcript: str, duration: float) -> Dict:
        """Analyze speaking pace (words per minute)"""
        words = transcript.split()
        word_count = len(words)
        wpm = (word_count / duration) * 60 if duration > 0 else 0
        
        # Optimal WPM: 150-180 for teaching
        if 150 <= wpm <= 180:
            pace_score = 10
        elif 120 <= wpm < 150 or 180 < wpm <= 200:
            pace_score = 8
        elif 100 <= wpm < 120 or 200 < wpm <= 220:
            pace_score = 6
        else:
            pace_score = 4
        
        return {
            "wpm": round(wpm, 2),
            "score": pace_score,
            "optimal_range": "150-180 WPM"
        }
    
    def _analyze_volume(self, y: np.ndarray) -> float:
        """Analyze volume consistency"""
        rms = librosa.feature.rms(y=y)[0]
        volume_mean = np.mean(rms)
        volume_std = np.std(rms)
        cv = volume_std / volume_mean if volume_mean > 0 else 1
        
        # Lower coefficient of variation = more consistent
        consistency_score = max(0, 10 - (cv * 5))
        return round(consistency_score, 2)
    
    def _analyze_tone(self, y: np.ndarray, sr: int) -> float:
        """Analyze tone variation (pitch variance)"""
        pitches, magnitudes = librosa.piptrack(y=y, sr=sr)
        pitch_values = []
        for t in range(pitches.shape[1]):
            index = magnitudes[:, t].argmax()
            pitch = pitches[index, t]
            if pitch > 0:
                pitch_values.append(pitch)
        
        if len(pitch_values) > 0:
            pitch_std = np.std(pitch_values)
            # Moderate variation is good (too monotone or too erratic is bad)
            if 20 < pitch_std < 100:
                tone_score = 10
            elif 10 < pitch_std <= 20 or 100 <= pitch_std < 150:
                tone_score = 7
            else:
                tone_score = 5
        else:
            tone_score = 5
        
        return round(tone_score, 2)
    
    def _analyze_filler_words(self, transcript: str, duration: float) -> Dict:
        """Count filler words"""
        transcript_lower = transcript.lower()
        filler_count = sum(transcript_lower.count(word) for word in self.filler_words)
        filler_rate = filler_count / duration if duration > 0 else 0
        
        # Optimal: < 2 fillers per minute
        if filler_rate < 2:
            filler_score = 10
        elif filler_rate < 4:
            filler_score = 7
        elif filler_rate < 6:
            filler_score = 5
        else:
            filler_score = 3
        
        return {
            "count": filler_count,
            "rate_per_minute": round(filler_rate, 2),
            "score": filler_score
        }
    
    def _analyze_language(self, transcript: str) -> float:
        """Basic language proficiency check"""
        # Simple heuristics: sentence length, punctuation, basic grammar indicators
        sentences = re.split(r'[.!?]+', transcript)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        if len(sentences) == 0:
            return 5.0
        
        avg_sentence_length = np.mean([len(s.split()) for s in sentences])
        
        # Check for basic grammar patterns
        has_questions = any('?' in s for s in sentences)
        has_variety = len(set([len(s.split()) for s in sentences])) > 2
        
        score = 5.0
        if 10 <= avg_sentence_length <= 25:
            score += 2
        if has_questions:
            score += 1
        if has_variety:
            score += 1
        
        return round(min(10, score), 2)
    
    def _calculate_communication_score(self, features: Dict) -> float:
        """Calculate weighted communication score"""
        weights = {
            "pronunciation_clarity": 0.15,
            "fluency": 0.15,
            "speaking_pace": 0.15,
            "volume_consistency": 0.10,
            "tone_variation": 0.15,
            "filler_word_frequency": 0.15,
            "language_proficiency": 0.15
        }
        
        pace_score = features["speaking_pace"]["score"] if isinstance(features["speaking_pace"], dict) else features["speaking_pace"]
        filler_score = features["filler_word_frequency"]["score"] if isinstance(features["filler_word_frequency"], dict) else features["filler_word_frequency"]
        
        score = (
            features["pronunciation_clarity"] * weights["pronunciation_clarity"] +
            features["fluency"] * weights["fluency"] +
            pace_score * weights["speaking_pace"] +
            features["volume_consistency"] * weights["volume_consistency"] +
            features["tone_variation"] * weights["tone_variation"] +
            filler_score * weights["filler_word_frequency"] +
            features["language_proficiency"] * weights["language_proficiency"]
        )
        
        return round(score, 2)
    
    def _identify_issues(self, features: Dict) -> List[str]:
        """Identify communication issues"""
        issues = []
        
        if features["pronunciation_clarity"] < 6:
            issues.append("Pronunciation clarity needs improvement")
        if features["fluency"] < 6:
            issues.append("Speech fluency could be better - too many pauses")
        if isinstance(features["speaking_pace"], dict) and features["speaking_pace"]["score"] < 6:
            issues.append(f"Speaking pace is not optimal ({features['speaking_pace']['wpm']:.1f} WPM)")
        if features["volume_consistency"] < 6:
            issues.append("Volume consistency needs improvement")
        if features["tone_variation"] < 6:
            issues.append("Tone variation is limited - consider more expressive delivery")
        if isinstance(features["filler_word_frequency"], dict) and features["filler_word_frequency"]["score"] < 6:
            issues.append(f"Too many filler words ({features['filler_word_frequency']['rate_per_minute']:.1f} per minute)")
        if features["language_proficiency"] < 6:
            issues.append("Language proficiency could be enhanced")
        
        return issues if issues else ["No major issues detected"]
    
    def _generate_suggestions(self, features: Dict) -> List[str]:
        """Generate improvement suggestions"""
        suggestions = []
        
        if features["pronunciation_clarity"] < 7:
            suggestions.append("Practice clear enunciation and articulation")
        if features["fluency"] < 7:
            suggestions.append("Reduce pauses and practice smooth transitions")
        if isinstance(features["speaking_pace"], dict):
            wpm = features["speaking_pace"]["wpm"]
            if wpm < 150:
                suggestions.append("Speak slightly faster to maintain engagement")
            elif wpm > 180:
                suggestions.append("Slow down slightly to improve comprehension")
        if features["tone_variation"] < 7:
            suggestions.append("Vary your tone and pitch to maintain interest")
        if isinstance(features["filler_word_frequency"], dict) and features["filler_word_frequency"]["score"] < 7:
            suggestions.append("Practice reducing filler words - use brief pauses instead")
        
        return suggestions if suggestions else ["Continue maintaining good communication practices"]

