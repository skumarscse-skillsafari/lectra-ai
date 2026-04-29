from typing import Dict, Optional
from audio_analyzer import AudioAnalyzer
from video_analyzer import VideoAnalyzer
from nlp_analyzer import NLPAnalyzer
import whisper
import os
import subprocess
import tempfile

class EvaluationEngine:
    """Main evaluation engine that orchestrates all analyses"""
    
    def __init__(self):
        self.audio_analyzer = AudioAnalyzer()
        self.video_analyzer = VideoAnalyzer()
        # Initialize NLP analyzer with environment variables
        self.nlp_analyzer = NLPAnalyzer()
        # Load Whisper model (base model for faster processing)
        try:
            self.whisper_model = whisper.load_model("base")
            print("[OK] Whisper model loaded successfully")
        except Exception as e:
            self.whisper_model = None
            print(f"[WARNING] Whisper model not loaded: {e}")
            print("[WARNING] Install openai-whisper: pip install openai-whisper")
    
    def evaluate(self, file_path: str, file_type: str, name: str, subject: str, level: str, experience: int) -> Dict:
        """Main evaluation function"""
        
        # Step 1: Extract audio and transcribe
        audio_path, transcript = self._extract_audio_and_transcribe(file_path, file_type)
        
        if not transcript:
            return {
                "error": "Failed to transcribe audio. Please ensure audio quality is clear."
            }
        
        # Step 2: Analyze audio
        audio_analysis = self.audio_analyzer.analyze(audio_path, transcript)
        
        # Step 3: Analyze video (if present)
        video_analysis = None
        if file_type == "video":
            video_analysis = self.video_analyzer.analyze(file_path)
        
        # Step 4: Calculate Communication & Delivery score
        communication_score = self._calculate_communication_delivery(audio_analysis, video_analysis)
        
        # Step 5: Analyze teaching quality
        teaching_quality = self.nlp_analyzer.analyze_teaching_quality(transcript)
        
        # Step 6: Analyze subject competency
        subject_competency = self.nlp_analyzer.analyze_subject_competency(transcript, subject)
        
        # Step 7: Analyze Bloom's taxonomy
        blooms_taxonomy = self.nlp_analyzer.analyze_blooms_taxonomy(transcript)
        
        # Step 8: Analyze GAPE 4.0
        gape_4_0 = self.nlp_analyzer.analyze_gape_4_0(transcript, level)
        
        # Step 9: Calculate final score
        final_score = self._calculate_final_score(
            communication_score,
            teaching_quality["score"],
            subject_competency["score"],
            blooms_taxonomy["score"],
            gape_4_0["score"]
        )
        
        # Step 10: Generate recommendation
        recommendation = self._generate_recommendation(final_score)
        
        # Compile full report
        report = {
            "candidate_info": {
                "name": name,
                "subject": subject,
                "level": level,
                "experience": experience
            },
            "transcript": transcript,
            "dimensions": {
                "communication_delivery": {
                    "score": communication_score["score"],
                    "weight": 0.25,
                    "audio_analysis": audio_analysis,
                    "video_analysis": video_analysis,
                    "has_video": video_analysis is not None
                },
                "teaching_quality": {
                    "score": teaching_quality["score"],
                    "weight": 0.25,
                    "details": teaching_quality
                },
                "subject_competency": {
                    "score": subject_competency["score"],
                    "weight": 0.20,
                    "details": subject_competency
                },
                "blooms_taxonomy": {
                    "score": blooms_taxonomy["score"],
                    "weight": 0.15,
                    "details": blooms_taxonomy
                },
                "gape_4_0": {
                    "score": gape_4_0["score"],
                    "weight": 0.15,
                    "details": gape_4_0
                }
            },
            "final_score": final_score,
            "recommendation": recommendation,
            "summary": self._generate_summary(
                communication_score,
                teaching_quality,
                subject_competency,
                blooms_taxonomy,
                gape_4_0
            )
        }
        
        # Cleanup temporary audio file
        if audio_path != file_path and os.path.exists(audio_path):
            try:
                os.remove(audio_path)
            except:
                pass
        
        return report
    
    def _extract_audio_and_transcribe(self, file_path: str, file_type: str) -> tuple:
        """Extract audio from video if needed and transcribe"""
        audio_path = file_path
        
        # If video, extract audio using ffmpeg
        if file_type == "video":
            temp_audio = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
            temp_audio_path = temp_audio.name
            temp_audio.close()
            
            try:
                # Extract audio using ffmpeg
                subprocess.run(
                    [
                        "ffmpeg", "-i", file_path, "-vn", "-acodec", "pcm_s16le",
                        "-ar", "16000", "-ac", "1", "-y", temp_audio_path
                    ],
                    check=True,
                    capture_output=True
                )
                audio_path = temp_audio_path
            except Exception as e:
                print(f"FFmpeg error: {e}")
                # Fallback: try to use file directly
                audio_path = file_path
        
        # Transcribe using Whisper
        transcript = ""
        if self.whisper_model:
            try:
                result = self.whisper_model.transcribe(audio_path)
                transcript = result["text"]
            except Exception as e:
                print(f"Whisper transcription error: {e}")
        
        return audio_path, transcript
    
    def _calculate_communication_delivery(self, audio_analysis: Dict, video_analysis: Optional[Dict]) -> Dict:
        """Calculate Communication & Delivery score (25%)"""
        audio_score = audio_analysis.get("score", 5.0)
        
        if video_analysis:
            # Combine audio and video scores
            video_score = video_analysis.get("score", 5.0)
            # Weight: 60% audio, 40% video
            combined_score = (audio_score * 0.6) + (video_score * 0.4)
            
            return {
                "score": round(combined_score, 2),
                "audio_score": audio_score,
                "video_score": video_score,
                "has_video": True,
                "issues": audio_analysis.get("issues", []) + video_analysis.get("issues", []),
                "suggestions": audio_analysis.get("suggestions", []) + video_analysis.get("suggestions", [])
            }
        else:
            # Audio-only: normalize to full scale (no penalty)
            return {
                "score": round(audio_score, 2),
                "audio_score": audio_score,
                "video_score": None,
                "has_video": False,
                "issues": audio_analysis.get("issues", []),
                "suggestions": audio_analysis.get("suggestions", [])
            }
    
    def _calculate_final_score(self, communication: Dict, teaching: float, competency: float, blooms: float, gape: float) -> float:
        """Calculate final weighted score"""
        final_score = (
            communication["score"] * 0.25 +
            teaching * 0.25 +
            competency * 0.20 +
            blooms * 0.15 +
            gape * 0.15
        )
        
        # Scale to 0-100
        return round(final_score * 10, 2)
    
    def _generate_recommendation(self, final_score: float) -> Dict:
        """Generate hire recommendation"""
        if final_score >= 80:
            recommendation = "Hire"
            confidence = "High"
        elif final_score >= 65:
            recommendation = "Manual Review"
            confidence = "Medium"
        else:
            recommendation = "Not Recommended"
            confidence = "High"
        
        return {
            "status": recommendation,
            "confidence": confidence,
            "score_range": f"{final_score}/100"
        }
    
    def _generate_summary(self, communication: Dict, teaching: Dict, competency: Dict, blooms: Dict, gape: Dict) -> Dict:
        """Generate evaluation summary"""
        return {
            "top_strengths": [
                f"Communication & Delivery: {communication['score']}/10",
                f"Teaching Quality: {teaching['score']}/10",
                f"Subject Competency: {competency['score']}/10"
            ],
            "areas_for_improvement": (
                communication.get("issues", [])[:2] +
                teaching.get("weaknesses", [])[:1] +
                competency.get("errors", [])[:1]
            )[:3],
            "bloom_distribution": blooms.get("distribution", {}),
            "overall_assessment": "Comprehensive evaluation completed across all five dimensions."
        }

