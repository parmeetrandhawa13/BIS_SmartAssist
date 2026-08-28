from app.schemas.chat import SourceCard


def make_source_cards(results: list[dict]) -> list[SourceCard]:
    cards: list[SourceCard] = []
    seen: set[str] = set()
    for item in results[:5]:
        source_id = f"{item['source_type']}:{item['id']}"
        if source_id in seen:
            continue
        seen.add(source_id)
        title = item.get("title") or item.get("qco_title") or item.get("question") or item.get("scheme_name") or item.get("topic") or "BIS source"
        source_name = item.get("source_name")
        if not source_name and str(title).lower().startswith("demo"):
            source_name = "DEMO DATA - REPLACE WITH VERIFIED OFFICIAL SOURCE"
        cards.append(
            SourceCard(
                id=source_id,
                source=source_name or "BIS / Government Gazette / Official Source",
                source_type=item["source_type"],
                standard=item.get("standard_number"),
                standard_number=item.get("standard_number"),
                title=title,
                relevance=item.get("relevance") or "Matched terms in the user query and curated BIS knowledge base.",
                source_url=item.get("source_url"),
                url=item.get("source_url"),
                last_verified=item["last_verified"],
            )
        )
    return cards


def validate_citations(answer: str, sources: list[SourceCard]) -> bool:
    if not answer.strip():
        return False
    return bool(sources)
