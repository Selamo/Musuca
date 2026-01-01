from fastapi import APIRouter, File, UploadFile, HTTPException
import shutil
import os
import uuid
from app.core.config import settings

router = APIRouter()

@router.post("/upload")
async def upload_audio(
    file: UploadFile = File(...)
):
    """
    Upload an audio file (MP3, WAV) for transcription or processing.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
        
    allowed_extensions = {".mp3", ".wav", ".m4a", ".ogg"}
    ext = os.path.splitext(file.filename)[1].lower()
    
    if ext not in allowed_extensions:
        raise HTTPException(status_code=400, detail=f"File type not support. Allowed: {allowed_extensions}")
    
    # Create upload directory if not exists
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    
    # Generate unique filename
    file_id = str(uuid.uuid4())
    filename = f"{file_id}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, filename)
    
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Call Transcription Service (Gemini)
        from app.services.gemini_transcription import gemini_transcription_service
        transcription_result = await gemini_transcription_service.transcribe_audio(file_path)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")
        
    return {
        "id": file_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "path": file_path,
        "transcription": transcription_result
    }
