from fastapi import APIRouter, HTTPException
from app.services.teaching import teaching_service
from pydantic import BaseModel
from typing import Optional, Dict, Any

router = APIRouter()

class LessonRequest(BaseModel):
    song_title: str
    user_level: str = "Beginner"
    context: Optional[Dict[str, Any]] = None

@router.post("/plan")
async def get_lesson_plan(request: LessonRequest):
    """
    Generate a lesson plan for a song.
    """
    result = await teaching_service.create_lesson_plan(
        song_title=request.song_title, 
        user_level=request.user_level,
        past_performance=request.context
    )
    
    if "error" in result:
        raise HTTPException(status_code=500, detail=result["error"])
        
    return result
