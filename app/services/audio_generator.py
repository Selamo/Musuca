from app.core.config import settings
import requests
import os
from typing import List, Dict, Any

class AudioGenerationService:
    def __init__(self):
        self.api_key = settings.YARNGPT_API_KEY
        self.api_url = "https://yarngpt.ai/api/v1/tts"
        
        # Mapping SATB parts to YarnGPT voices
        self.voice_mapping = {
            "soprano": "Idera",  # Melodic, gentle
            "alto": "Remi",      # Melodious, warm
            "tenor": "Jude",     # Warm, confident
            "bass": "Adam"       # Deep, Clear
        }
        
        self.available_voices = {
            "Idera": "Melodic, gentle",
            "Emma": "Authoritative, deep",
            "Zainab": "Soothing, gentle",
            "Osagie": "Smooth, calm",
            "Wura": "Young, sweet",
            "Jude": "Warm, confident",
            "Chinenye": "Engaging, warm",
            "Tayo": "Upbeat, energetic",
            "Regina": "Mature, warm",
            "Femi": "Rich, reassuring",
            "Adaora": "Warm, Engaging",
            "Umar": "Calm, smooth",
            "Mary": "Energetic, youthful",
            "Nonso": "Bold, resonant",
            "Remi": "Melodious, warm",
            "Adam": "Deep, Clear"
        }
        
    async def generate_singing(self, lyrics: str, music_data: List[Dict[str, Any]], voice: str = "soprano") -> bytes:
        """
        Generate singing audio using YarnGPT.
        """
        if not self.api_key:
            print("YarnGPT API Key missing.")
            return b"mock_audio_data"

        # Determine voice ID
        voice_id = self.voice_mapping.get(voice.lower())
        if not voice_id:
            # Check if user passed a specific YarnGPT voice name directy
            if voice in self.available_voices:
                voice_id = voice
            else:
                voice_id = "Idera" # Default fallback

        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }
        
        # YarnGPT currently takes just text. 
        # Future: If they support musicXML/prosody, we'd add it here.
        payload = {
            "text": lyrics,
            "voice": voice_id
        }
        
        try:
            # Using synchronous requests in async def (should ideally use aiohttp or run_in_executor)
            # For MVP simplicity, we keep requests but be aware it blocks.
            response = requests.post(self.api_url, headers=headers, json=payload, stream=True)
            
            if response.status_code == 200:
                return response.content
            else:
                print(f"YarnGPT Error {response.status_code}: {response.text}")
                return b""
                
        except Exception as e:
            print(f"YarnGPT Exception: {str(e)}")
            return b""

    async def generate_tone(self, pitch_midi: int, duration: float) -> str:
        """
        Generate a single tone file (e.g., using ffmpeg or synthesis) for Virtual Piano.
        Returns path to generated file or data URI.
        """
        # Could use a library like Pydub or Scipy to generate a sine wave WAV
        pass

audio_generation_service = AudioGenerationService()
