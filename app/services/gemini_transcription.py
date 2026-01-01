import google.generativeai as genai
import os
from app.core.config import settings
from typing import Dict, Any

class GeminiTranscriptionService:
    def __init__(self):
        if settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            print("Warning: GEMINI_API_KEY not set. Transcription will fail.")

    async def transcribe_audio(self, audio_path: str) -> Dict[str, Any]:
        """
        Transcribe audio to solfa notation and notes using Gemini 1.5 Flash.
        """
        if not settings.GEMINI_API_KEY:
             return {"error": "Gemini API Key missing"}

        try:
            # Upload the file to Gemini
            audio_file = genai.upload_file(path=audio_path)
            
            prompt = """
            Listen to this audio. 
            1. Identify the key and tempo.
            2. Transcribe the melody into Solfa notation (Do, Re, Mi...).
            3. Provide a JSON response with:
               - key
               - tempo
               - solfa_notation: list of syllables
               - notes: list of objects with {pitch, duration} (approximate)
            """
            
            response = self.model.generate_content([prompt, audio_file])
            
            # Cleanup
            # genai.delete_file(audio_file.name) # good practice if supported/needed
            
            # Simple parsing (in reality we'd want structured output or Pydantic parser)
            return {"raw_response": response.text}

        except Exception as e:
            return {"error": str(e)}

gemini_transcription_service = GeminiTranscriptionService()
