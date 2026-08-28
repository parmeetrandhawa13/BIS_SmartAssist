from app.schemas.chat import Confidence


def calculate_confidence(results: list[dict]) -> Confidence:
    if not results:
        return Confidence.NO_EVIDENCE
    top_score = max(item.get("score", 0) for item in results)
    source_count = len({(item.get("source_type"), item.get("id")) for item in results})
    if top_score >= 95:
        return Confidence.HIGH
    if top_score >= 55 and source_count >= 2:
        return Confidence.MEDIUM
    if top_score >= 35:
        return Confidence.LOW
    return Confidence.NO_EVIDENCE
