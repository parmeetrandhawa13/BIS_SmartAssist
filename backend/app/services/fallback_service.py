from app.schemas.chat import ChatResponse, Confidence
from app.services.language_service import safe_refusal


DISCLAIMER = "This assistant provides informational guidance based on its curated knowledge base and is not a substitute for official BIS certification, regulatory advice, or professional compliance advice. Full-text Indian Standards may be subject to BIS access/licensing restrictions."


def out_of_scope_response(language: str) -> ChatResponse:
    answer = "I'm BIS SmartAssist, designed to help with Indian Standards and BIS services. Ask me about standards, certification, hallmarking, QCO requirements, or consumer BIS guidance."
    if language == "hi":
        answer = "मैं BIS SmartAssist हूँ। मैं Indian Standards, BIS services, certification, hallmarking, QCO requirements और consumer BIS guidance में मदद करता हूँ।"
    return ChatResponse(answer=answer, intent="OUT_OF_SCOPE", language=language, confidence=Confidence.NO_EVIDENCE, sources=[], disclaimer=DISCLAIMER)


def no_evidence_response(intent: str, language: str) -> ChatResponse:
    return ChatResponse(answer=safe_refusal(language), intent=intent, language=language, confidence=Confidence.NO_EVIDENCE, sources=[], disclaimer=DISCLAIMER)
