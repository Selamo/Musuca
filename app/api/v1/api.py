from fastapi import APIRouter
from app.api.v1.endpoints import documents, audio, generation, grading, teaching

api_router = APIRouter()
api_router.include_router(documents.router, prefix="/documents", tags=["documents"])
api_router.include_router(audio.router, prefix="/audio", tags=["audio"])
api_router.include_router(generation.router, prefix="/generation", tags=["generation"])
api_router.include_router(grading.router, prefix="/grading", tags=["grading"])
api_router.include_router(teaching.router, prefix="/teaching", tags=["teaching"])
