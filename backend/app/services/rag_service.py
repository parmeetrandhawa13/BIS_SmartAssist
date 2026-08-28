from app.config import get_settings
from app.schemas.chat import ChatResponse, Confidence, StandardSearchRequest
from app.services.cache_service import get_cached_response, normalize_query, record_query, set_cached_response
from app.services.citation_service import make_source_cards, validate_citations
from app.services.confidence_service import calculate_confidence
from app.services.fallback_service import DISCLAIMER, no_evidence_response, out_of_scope_response
from app.services.intent_service import Intent, detect_intent
from app.services.language_service import detect_language
from app.services.llm_service import get_llm_provider
from app.services.retrieval_router import retrieve_evidence

CACHE_VERSION = "v3"


def _demo_answer(query: str, intent: str, evidence: list[dict], language: str, confidence: Confidence) -> str:
    standards = [item for item in evidence if item["source_type"] == "standard"]
    qcos = [item for item in evidence if item["source_type"] == "qco"]
    faqs = [item for item in evidence if item["source_type"] == "faq"]
    schemes = [item for item in evidence if item["source_type"] == "scheme"]
    hallmarks = [item for item in evidence if item["source_type"] == "hallmarking"]

    if language == "hi":
        if hallmarks or intent == Intent.HALLMARKING:
            item = hallmarks[0] if hallmarks else evidence[0]
            return f"उपलब्ध स्रोत के आधार पर: {item.get('content') or item.get('answer')} कृपया HUID/हॉलमार्क विवरण official BIS-supported verification channel पर जांचें।"
        if standards:
            std = standards[0]
            prefix = "संभावित लागू मानक" if confidence != Confidence.HIGH else "मिला हुआ मानक"
            qco_text = " QCO/mandatory status के लिए उपलब्ध demo entry कहती है: " + qcos[0]["mandatory"] + "." if qcos else " QCO/mandatory status उपलब्ध स्रोतों से पुष्ट नहीं हुआ।"
            return f"{prefix}: {std['standard_number']} - {std['title']}. Scope: {std['scope']}.{qco_text} कृपया production use से पहले official BIS source से सत्यापित करें।"
        return evidence[0].get("answer") or evidence[0].get("description") or evidence[0].get("content")

    if standards:
        if intent == Intent.HALLMARKING and hallmarks:
            item = hallmarks[0]
            return f"{item['topic']}: {item['content']}"
        std = standards[0]
        heading = "Potentially applicable standard" if intent == Intent.PRODUCT_TO_STANDARD or confidence != Confidence.HIGH else "Matched standard"
        qco_text = f" Certification/QCO status in the curated dataset: {qcos[0]['mandatory']}." if qcos else " I could not verify mandatory certification/QCO status from the available knowledge base."
        scope = str(std["scope"]).rstrip(".")
        return f"{heading}: {std['standard_number']} - {std['title']}. Why it matched: {std['relevance']} Scope: {scope}.{qco_text} Last verified: {std['last_verified']}."
    if qcos:
        qco = qcos[0]
        return f"I found a QCO-related evidence record for {qco['product_description']}. Standard: {qco['standard_number'] or 'not specified in this record'}. Mandatory status: {qco['mandatory']}. This is demo data and must be replaced or verified before compliance decisions."
    if schemes:
        scheme = schemes[0]
        return f"{scheme['scheme_name']}: {scheme['description']} Process supported by this dataset: {scheme['process']} Use official BIS sources before acting."
    if hallmarks:
        item = hallmarks[0]
        return f"{item['topic']}: {item['content']}"
    if faqs:
        return faqs[0]["answer"]
    return evidence[0].get("answer") or evidence[0].get("description") or evidence[0].get("content")


def answer_query(query: str, selected_language: str | None = None, use_cache: bool = True) -> ChatResponse:
    settings = get_settings()
    language = detect_language(query, selected_language)
    normalized = normalize_query(f"{CACHE_VERSION}:{language}:{query}")
    if use_cache:
        cached = get_cached_response(normalized)
        if cached:
            return ChatResponse(**cached)

    intent = detect_intent(query)
    if intent == Intent.OUT_OF_SCOPE:
        response = out_of_scope_response(language)
        record_query(normalized, response.intent, response.confidence.value)
        return response

    evidence, retrieval_meta = retrieve_evidence(query, intent.value, limit=5)
    confidence = calculate_confidence(evidence)
    if confidence == Confidence.NO_EVIDENCE:
        response = no_evidence_response(intent.value, language)
        record_query(normalized, response.intent, response.confidence.value)
        return response

    sources = make_source_cards(evidence)
    llm = get_llm_provider(settings.llm_provider, settings.llm_api_key)
    if llm.is_available() and confidence in {Confidence.HIGH, Confidence.MEDIUM}:
        answer = llm.generate_answer(query, evidence[:5], language)
    else:
        answer = _demo_answer(query, intent, evidence[:5], language, confidence)

    needs_clarification = confidence == Confidence.LOW
    clarifying_question = None
    if needs_clarification:
        clarifying_question = "Please share product type, material, application, and intended use so I can verify a better match."
        if language == "hi":
            clarifying_question = "कृपया product type, material, application और intended use बताएं ताकि बेहतर match verify किया जा सके।"

    if not validate_citations(answer, sources):
        response = no_evidence_response(intent.value, language)
    else:
        response = ChatResponse(
            answer=answer,
            intent=intent.value,
            language=language,
            confidence=confidence,
            needs_clarification=needs_clarification,
            clarifying_question=clarifying_question,
            sources=sources,
            disclaimer=DISCLAIMER,
            metadata={"demo_mode": settings.demo_mode, "llm_used": llm.is_available(), **retrieval_meta},
        )

    if use_cache:
        set_cached_response(normalized, response.model_dump(mode="json"))
    record_query(normalized, response.intent, response.confidence.value)
    return response


def answer_standard_search(request: StandardSearchRequest) -> ChatResponse:
    parts = [request.product_name, request.product_description, request.material, request.application, request.intended_use]
    query = " ".join(part for part in parts if part)
    return answer_query(query, request.language, use_cache=True)
