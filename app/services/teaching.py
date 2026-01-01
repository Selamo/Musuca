import google.generativeai as genai
from app.core.config import settings
from typing import Dict, Any, List

class TeachingService:
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            
    async def create_lesson_plan(self, song_title: str, user_level: str, past_performance: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Generate a structured lesson plan for a song.
        """
        if not self.model:
            return {"error": "Gemini not configured"}
            
        prompt = f"""
        Create a music lesson plan.
        Song: {song_title}
        Student Level: {user_level}
        Past Performance Context: {past_performance}
        
        Output format (JSON):
        {{
            "sections": [
                {{
                    "id": 1,
                    "focus": "Bars 1-4",
                    "goal": "Master the rhythm",
                    "difficulty": "Easy",
                    "instructions": "..."
                }}
            ],
            "tips": ["..."]
        }}
        """
        try:
            response = self.model.generate_content(prompt)
            # return json.loads(response.text) # In real app, we'd enable JSON mode or parse strictly
            return {"plan_raw": response.text}
        except Exception as e:
            return {"error": str(e)}

teaching_service = TeachingService()
