from fastapi import APIRouter, File, UploadFile, HTTPException
from typing import List, Optional
import shutil
import os
import uuid
from app.core.config import settings

router = APIRouter()

@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...)
):
    """
    Upload a document (PDF or Image) for processing.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")
        
    allowed_extensions = {".pdf", ".png", ".jpg", ".jpeg", ".bmp"}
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
            
        # Process Document
        from app.services.omr import omr_service
        from app.services.music_parser import music_parser
        
        processing_result = {}
        
        if ext in [".png", ".jpg", ".jpeg", ".bmp", ".pdf"]:
            # 1. Run OMR
            musicxml_path = await omr_service.process_image(file_path)
            # 2. Parse MusicXML
            if musicxml_path and os.path.exists(musicxml_path):
                 processing_result = music_parser.parse_musicxml(musicxml_path)
            else:
                 processing_result = {"status": "OMR failed or simulated path not found"}
                 
        elif ext in [".xml", ".musicxml", ".mxl"]:
             # Direct processing
             processing_result = music_parser.parse_musicxml(file_path)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")
        
    return {
        "id": file_id,
        "filename": file.filename,
        "content_type": file.content_type,
        "path": file_path,
        "result": processing_result
    }
