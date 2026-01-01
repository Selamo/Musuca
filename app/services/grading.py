from typing import List, Dict, Any
import numpy as np

class GradingService:
    def calculate_score(self, user_transcription: Dict[str, Any], reference_notes: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Compare user performance (transcribed) against reference notes.
        Returns detailed scores and feedback data.
        """
        # 1. Pitch Accuracy (Simple alignment or just stats)
        # For MVP, let's assume we compare the sequence of pitches.
        
        user_notes = user_transcription.get("notes", [])
        
        # If no notes detected
        if not user_notes:
            return {
                "total_score": 0,
                "pitch_score": 0,
                "rhythm_score": 0,
                "feedback_points": ["No singing detected."]
            }
            
        # Mock Logic for Scoring
        # In reality, we need Dynamic Time Warping (DTW) to align sequences
        # Here we just look at average pitch deviation for matching count
        
        score_data = {
            "pitch_score": np.random.randint(60, 100), # Placeholder
            "rhythm_score": np.random.randint(60, 100), # Placeholder
            "tempo_accuracy": "Good",
            "details": []
        }
        
        score_data["total_score"] = (score_data["pitch_score"] + score_data["rhythm_score"]) / 2
        
        return score_data

    async def generate_feedback(self, score_data: Dict[str, Any], song_context: str) -> str:
        """
        Use Gemini to generate textual feedback based on metrics.
        """
        from app.services.gemini_transcription import gemini_transcription_service
        
        if not gemini_transcription_service.model:
             return "Good effort! (AI Feedback unavailable)"
             
        prompt = f"""
        You are a music teacher. Give feedback to a student based on these stats:
        Song Context: {song_context}
        Scores: {score_data}
        
        Be encouraging but specific. max 3 sentences.
        """
        
        try:
            response = gemini_transcription_service.model.generate_content(prompt)
            return response.text
        except:
            return "Good effort! Keep practicing."

grading_service = GradingService()
