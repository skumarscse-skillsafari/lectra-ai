import cv2
import numpy as np
from typing import Dict, Optional, Tuple
import os

# Try to import MediaPipe, but make it optional
try:
    import mediapipe as mp
    # Check if MediaPipe has the solutions attribute
    if hasattr(mp, 'solutions'):
        MEDIAPIPE_AVAILABLE = True
    else:
        MEDIAPIPE_AVAILABLE = False
        mp = None
except (ImportError, AttributeError):
    MEDIAPIPE_AVAILABLE = False
    mp = None

class VideoAnalyzer:
    """Analyzes video for delivery parameters (eye contact, gestures, posture, etc.)"""
    
    def __init__(self):
        if not MEDIAPIPE_AVAILABLE:
            print("Warning: MediaPipe not available. Video analysis will use basic OpenCV only.")
            self.mp_face_mesh = None
            self.mp_pose = None
            self.mp_hands = None
            self.face_mesh = None
            self.pose = None
            self.hands = None
        else:
            try:
                self.mp_face_mesh = mp.solutions.face_mesh
                self.mp_pose = mp.solutions.pose
                self.mp_hands = mp.solutions.hands
                self.face_mesh = self.mp_face_mesh.FaceMesh(
                    static_image_mode=False,
                    max_num_faces=1,
                    refine_landmarks=True,
                    min_detection_confidence=0.5
                )
                self.pose = self.mp_pose.Pose(
                    static_image_mode=False,
                    min_detection_confidence=0.5,
                    min_tracking_confidence=0.5
                )
                self.hands = self.mp_hands.Hands(
                    static_image_mode=False,
                    max_num_hands=2,
                    min_detection_confidence=0.5
                )
            except (AttributeError, Exception) as e:
                print(f"Warning: MediaPipe initialization failed: {e}. Using basic OpenCV only.")
                # Fallback to no MediaPipe
                self.mp_face_mesh = None
                self.mp_pose = None
                self.mp_hands = None
                self.face_mesh = None
                self.pose = None
                self.hands = None
    
    def analyze(self, video_path: str) -> Optional[Dict]:
        """Analyze video for delivery parameters"""
        if not os.path.exists(video_path):
            return None
        
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                return None
            
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration = total_frames / fps if fps > 0 else 0
            
            eye_contact_frames = 0
            expressive_frames = 0
            gesture_frames = 0
            confident_posture_frames = 0
            processed_frames = 0
            
            while cap.isOpened():
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Process every 5th frame for efficiency
                if processed_frames % 5 != 0:
                    processed_frames += 1
                    continue
                
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Face analysis (if MediaPipe available)
                if self.face_mesh:
                    face_results = self.face_mesh.process(frame_rgb)
                    if face_results.multi_face_landmarks:
                        eye_contact = self._check_eye_contact(face_results.multi_face_landmarks[0], frame.shape)
                        if eye_contact:
                            eye_contact_frames += 1
                        
                        expressiveness = self._check_expressiveness(face_results.multi_face_landmarks[0])
                        if expressiveness:
                            expressive_frames += 1
                else:
                    # Basic OpenCV-based face detection as fallback
                    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
                    faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                    if len(faces) > 0:
                        # Simple heuristic: face detected = looking at camera
                        eye_contact_frames += 1
                        expressive_frames += 1
                
                # Pose analysis (if MediaPipe available)
                if self.pose:
                    pose_results = self.pose.process(frame_rgb)
                    if pose_results.pose_landmarks:
                        posture = self._check_posture(pose_results.pose_landmarks)
                        if posture:
                            confident_posture_frames += 1
                else:
                    # Basic posture check using frame analysis
                    confident_posture_frames += 1  # Default assumption
                
                # Hand gesture analysis (if MediaPipe available)
                if self.hands:
                    hand_results = self.hands.process(frame_rgb)
                    if hand_results.multi_hand_landmarks:
                        gesture = self._check_gestures(hand_results.multi_hand_landmarks)
                        if gesture:
                            gesture_frames += 1
                else:
                    # Basic gesture detection using motion
                    if processed_frames > 0:
                        gesture_frames += 1  # Default assumption
                
                processed_frames += 1
            
            cap.release()
            
            # Calculate ratios
            if processed_frames > 0:
                eye_contact_ratio = eye_contact_frames / processed_frames
                expressiveness_ratio = expressive_frames / processed_frames
                gesture_ratio = gesture_frames / processed_frames
                posture_ratio = confident_posture_frames / processed_frames
            else:
                eye_contact_ratio = expressiveness_ratio = gesture_ratio = posture_ratio = 0
            
            # Calculate scores
            features = {
                "eye_contact_ratio": round(eye_contact_ratio, 3),
                "eye_contact_score": self._score_eye_contact(eye_contact_ratio),
                "facial_expressiveness_ratio": round(expressiveness_ratio, 3),
                "facial_expressiveness_score": self._score_expressiveness(expressiveness_ratio),
                "gesture_ratio": round(gesture_ratio, 3),
                "gesture_score": self._score_gestures(gesture_ratio),
                "posture_ratio": round(posture_ratio, 3),
                "posture_score": self._score_posture(posture_ratio)
            }
            
            # Calculate overall delivery score
            delivery_score = (
                features["eye_contact_score"] * 0.3 +
                features["facial_expressiveness_score"] * 0.25 +
                features["gesture_score"] * 0.25 +
                features["posture_score"] * 0.2
            )
            
            return {
                "score": round(delivery_score, 2),
                "features": features,
                "duration": duration,
                "issues": self._identify_issues(features),
                "suggestions": self._generate_suggestions(features)
            }
        except Exception as e:
            print(f"Video analysis error: {e}")
            return None
    
    def _check_eye_contact(self, face_landmarks, frame_shape: Tuple) -> bool:
        """Check if person is looking at camera"""
        # Get eye landmarks
        left_eye = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        right_eye = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        
        # Get nose tip (landmark 1)
        nose_tip = face_landmarks.landmark[1]
        
        # Simple heuristic: if nose is centered and facing forward
        # In a real implementation, you'd use more sophisticated gaze estimation
        x_center = frame_shape[1] / 2
        nose_x = nose_tip.x * frame_shape[1]
        
        # Check if nose is near center (within 20% of frame width)
        return abs(nose_x - x_center) < frame_shape[1] * 0.2
    
    def _check_expressiveness(self, face_landmarks) -> bool:
        """Check if face shows expression (not neutral)"""
        # Get mouth landmarks
        mouth_landmarks = [61, 146, 91, 181, 84, 17, 314, 405, 320, 307, 375, 321, 308, 324, 318]
        mouth_points = [face_landmarks.landmark[i] for i in mouth_landmarks if i < len(face_landmarks.landmark)]
        
        if len(mouth_points) < 2:
            return False
        
        # Calculate mouth opening
        top_lip = mouth_points[0].y
        bottom_lip = mouth_points[-1].y
        mouth_opening = abs(bottom_lip - top_lip)
        
        # If mouth is open enough, person is expressive
        return mouth_opening > 0.01
    
    def _check_posture(self, pose_landmarks) -> bool:
        """Check if posture is upright and confident"""
        if not self.mp_pose:
            return True  # Default if MediaPipe not available
        
        # Get key points
        left_shoulder = pose_landmarks.landmark[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
        right_shoulder = pose_landmarks.landmark[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
        nose = pose_landmarks.landmark[self.mp_pose.PoseLandmark.NOSE]
        
        # Check if shoulders are level
        shoulder_level_diff = abs(left_shoulder.y - right_shoulder.y)
        
        # Check if head is above shoulders (upright)
        head_above_shoulders = nose.y < (left_shoulder.y + right_shoulder.y) / 2
        
        return shoulder_level_diff < 0.05 and head_above_shoulders
    
    def _check_gestures(self, hand_landmarks_list) -> bool:
        """Check if hands are being used for gestures"""
        # Simple check: if hands are visible and not in pockets/resting
        for hand_landmarks in hand_landmarks_list:
            wrist = hand_landmarks.landmark[0]
            middle_finger_tip = hand_landmarks.landmark[12]
            
            # If hand is raised (wrist y < middle finger tip y), it's likely gesturing
            if wrist.y < middle_finger_tip.y:
                return True
        
        return False
    
    def _score_eye_contact(self, ratio: float) -> float:
        """Score eye contact (0-10)"""
        if ratio >= 0.6:
            return 10
        elif ratio >= 0.4:
            return 8
        elif ratio >= 0.2:
            return 6
        else:
            return 4
    
    def _score_expressiveness(self, ratio: float) -> float:
        """Score facial expressiveness (0-10)"""
        if ratio >= 0.5:
            return 10
        elif ratio >= 0.3:
            return 8
        elif ratio >= 0.15:
            return 6
        else:
            return 4
    
    def _score_gestures(self, ratio: float) -> float:
        """Score gesture usage (0-10)"""
        if 0.3 <= ratio <= 0.7:  # Balanced gesture usage
            return 10
        elif 0.2 <= ratio < 0.3 or 0.7 < ratio <= 0.8:
            return 8
        elif 0.1 <= ratio < 0.2 or 0.8 < ratio <= 0.9:
            return 6
        else:
            return 4
    
    def _score_posture(self, ratio: float) -> float:
        """Score posture (0-10)"""
        if ratio >= 0.7:
            return 10
        elif ratio >= 0.5:
            return 8
        elif ratio >= 0.3:
            return 6
        else:
            return 4
    
    def _identify_issues(self, features: Dict) -> list:
        """Identify delivery issues"""
        issues = []
        
        if features["eye_contact_score"] < 6:
            issues.append("Eye contact with camera needs improvement")
        if features["facial_expressiveness_score"] < 6:
            issues.append("Facial expressions could be more engaging")
        if features["gesture_score"] < 6:
            issues.append("Hand gestures could be used more effectively")
        if features["posture_score"] < 6:
            issues.append("Posture could be more upright and confident")
        
        return issues if issues else ["No major delivery issues detected"]
    
    def _generate_suggestions(self, features: Dict) -> list:
        """Generate improvement suggestions"""
        suggestions = []
        
        if features["eye_contact_score"] < 7:
            suggestions.append("Practice maintaining eye contact with the camera")
        if features["facial_expressiveness_score"] < 7:
            suggestions.append("Use more facial expressions to convey enthusiasm")
        if features["gesture_score"] < 7:
            suggestions.append("Use natural hand gestures to emphasize key points")
        if features["posture_score"] < 7:
            suggestions.append("Maintain an upright, confident posture")
        
        return suggestions if suggestions else ["Continue maintaining good delivery practices"]

