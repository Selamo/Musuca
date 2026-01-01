from fastapi import APIRouter, File, UploadFile, HTTPException, Form
from app.services.grading import grading_service
from app.services.gemini_transcription import gemini_transcription_service
import shutil
import os
import uuid
import json
from app.core.config import settings

router = APIRouter()

@router.post("/submit")
async def submit_performance(
    file: UploadFile = File(...),
    reference_data: str = Form(...) # JSON string of expected notes
):
    """
    Submit a recording for grading against a reference part.
    """
    # Save Audio
    file_id = str(uuid.uuid4())
    ext = os.path.splitext(file.filename)[1]
    file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{ext}")
    
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
        
    # Transcribe User Audio
    # Re-use transcription service to get notes
    transcription = await gemini_transcription_service.transcribe_audio(file_path)
    
    if "error" in transcription:
        raise HTTPException(status_code=500, detail=transcription["error"])
        
    # Parse Reference
    try:
        ref_notes = json.loads(reference_data)
    except:
        ref_notes = []
        
    # Grade
    scores = grading_service.calculate_score(transcription, ref_notes)
    
    # Generate Feedback
    feedback = await grading_service.generate_feedback(scores, song_context="Practice Session")
    
    return {
        "id": file_id,
        "scores": scores,
        "feedback": feedback,
        "transcription": transcription
    }
