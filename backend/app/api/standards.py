from fastapi import APIRouter

from app.schemas.chat import StandardSearchRequest
from app.services.rag_service import answer_standard_search

router = APIRouter()


@router.post("/search-standard")
def search_standard(request: StandardSearchRequest):
    return answer_standard_search(request)
