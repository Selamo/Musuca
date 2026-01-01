from fastapi import APIRouter, HTTPException, Body
from app.services.audio_generator import audio_generation_service
from app.services.solfege import solfege_service
from typing import List, Optional, Dict, Any
from pydantic import BaseModel

router = APIRouter()

class GeneratePartRequest(BaseModel):
    lyrics: Optional[str] = None
    notes: List[Dict[str, Any]] # List of {pitch: "C4", duration: 1.0, ...}
    key: str = "C major"
    voice: str = "soprano" # Can be 'soprano', 'alto', 'tenor', 'bass' OR a specific YarnGPT voice name like 'Idera'
    mode: str = "solfege" # or "lyrics"

@router.post("/generate-part")
async def generate_part(request: GeneratePartRequest):
    """
    Generate audio for a specific musical part.
    """
    try:
        # Preprocess notes with solfege if mode is solfege
        music_data = request.notes
        if request.mode == "solfege":
            music_data = solfege_service.process_sequence(music_data, request.key)
            
        # Generate audio
        # If lyrics are provided and mode is lyrics, use them. 
        # Otherwise use generated solfege syllables.
        
        text_content = request.lyrics
        if request.mode == "solfege":
            # Extract solfege syllables to form the "text"
            text_content = " ".join([n.get("solfege", "") for n in music_data if n.get("type", "note") == "note"])

        audio_bytes = await audio_generation_service.generate_singing(
            lyrics=text_content,
            music_data=music_data,
            voice=request.voice
        )
        
        # In a real app, we'd save this to a file and return the URL
        # For MVP, returning a mock ID or base64 would be typical, 
        # but let's assume we save it.
        
        import uuid
        import os
        from app.core.config import settings
        
        file_id = str(uuid.uuid4())
        filename = f"{file_id}.wav"
        os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
        file_path = os.path.join(settings.UPLOAD_DIR, filename)
        
        # Write bytes (mock implementation in service returns bytes)
        # Note: In real YarnGPT, we'd handle the response properly
        with open(file_path, "wb") as f:
            f.write(audio_bytes)
            
        return {
            "id": file_id,
            "path": file_path,
            "url": f"/static/{filename}" # Assuming static mount
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/tone/{pitch}")
async def get_tone(pitch: str, duration: float = 1.0):
    """
    Get a single tone for Virtual Piano.
    """
    # Placeholder for generating or retrieving a sample
    return {"message": f"Tone for {pitch} not implemented yet"}
