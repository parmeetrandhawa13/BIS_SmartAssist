from fastapi import APIRouter, HTTPException

from app.config import get_settings
from app.schemas.chat import ChatRequest, FeedbackRequest
from app.services.rag_service import answer_query

router = APIRouter()


@router.post("/chat")
def chat(request: ChatRequest):
    settings = get_settings()
    if len(request.query) > settings.max_query_length:
        raise HTTPException(status_code=422, detail="Query is too long.")
    return answer_query(request.query, request.language)


@router.post("/feedback")
def feedback(request: FeedbackRequest) -> dict:
    return {"status": "received", "message": "Thank you for helping improve BIS SmartAssist."}
