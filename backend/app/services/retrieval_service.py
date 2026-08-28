import math
import re
from collections import Counter

from app.database.database import get_connection
from app.services.intent_service import extract_standard_number


STOPWORDS = {
    "what", "which", "how", "does", "is", "are", "the", "and", "for", "with", "from", "about",
    "my", "i", "to", "a", "an", "bis", "standard", "standards", "applies", "apply",
    "applicable", "indian", "का", "की", "के", "है", "कैसे", "क्या", "और",
}


def tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[\w\u0900-\u097f]+", text.lower())
    return [token for token in tokens if token not in STOPWORDS and len(token) > 1]


def _row_to_dict(row, source_type: str, score: float, relevance: str) -> dict:
    data = dict(row)
    data["source_type"] = source_type
    data["score"] = score
    data["relevance"] = relevance
    return data


def exact_standard_lookup(query: str) -> list[dict]:
    standard = extract_standard_number(query)
    if not standard:
        return []
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM standards
            WHERE upper(standard_number) = upper(?)
               OR upper(standard_number) LIKE upper(?)
            """,
            (standard, f"{standard}%"),
        ).fetchall()
    return [_row_to_dict(row, "standard", 100, "Exact standard number match.") for row in rows]


def keyword_search(query: str, limit: int = 8) -> list[dict]:
    terms = tokenize(query)
    if not terms:
        return []
    results: list[dict] = []
    with get_connection() as conn:
        for table, source_type, fields in [
            ("standards", "standard", ["standard_number", "title", "scope", "category", "notes"]),
            ("qco_entries", "qco", ["product_category", "product_description", "standard_number", "qco_title", "mandatory"]),
            ("faqs", "faq", ["question", "answer", "category"]),
            ("schemes", "scheme", ["scheme_name", "description", "eligibility", "process"]),
            ("hallmarking", "hallmarking", ["topic", "content"]),
        ]:
            rows = conn.execute(f"SELECT * FROM {table}").fetchall()
            for row in rows:
                blob = " ".join(str(row[field] or "") for field in fields)
                row_terms = Counter(tokenize(blob))
                overlap = sum(row_terms.get(term, 0) for term in terms)
                if overlap:
                    score = min(90, 25 + overlap * 15 + math.log(len(row_terms) + 1))
                    results.append(_row_to_dict(row, source_type, score, f"Matched keyword(s): {', '.join(sorted(set(terms) & set(row_terms)))}."))
    return sorted(results, key=lambda item: item["score"], reverse=True)[:limit]


def qco_lookup(standard_number: str | None = None, product_text: str | None = None) -> list[dict]:
    with get_connection() as conn:
        if standard_number:
            rows = conn.execute("SELECT * FROM qco_entries WHERE upper(standard_number) = upper(?)", (standard_number,)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM qco_entries").fetchall()
    if standard_number:
        return [_row_to_dict(row, "qco", 80, "QCO entry linked to the matched standard.") for row in rows]
    terms = set(tokenize(product_text or ""))
    matched = []
    for row in rows:
        blob = f"{row['product_category']} {row['product_description']} {row['qco_title']}"
        overlap = terms & set(tokenize(blob))
        if overlap:
            matched.append(_row_to_dict(row, "qco", 60 + 10 * len(overlap), f"QCO product/category match: {', '.join(sorted(overlap))}."))
    return matched


def sqlite_hybrid_retrieve(query: str, intent: str, limit: int = 5) -> list[dict]:
    exact = exact_standard_lookup(query)
    results = exact + keyword_search(query, limit=10)
    if exact:
        results.extend(qco_lookup(exact[0].get("standard_number")))
    if intent in {"PRODUCT_TO_STANDARD", "QCO"}:
        results.extend(qco_lookup(product_text=query))

    deduped: dict[str, dict] = {}
    for item in results:
        key = f"{item['source_type']}:{item['id']}"
        if key not in deduped or item["score"] > deduped[key]["score"]:
            deduped[key] = item
    return sorted(deduped.values(), key=lambda item: item["score"], reverse=True)[:limit]


def get_source_record(source_type: str, source_id: int, score: float, relevance: str) -> dict | None:
    table_map = {
        "standard": "standards",
        "qco": "qco_entries",
        "faq": "faqs",
        "scheme": "schemes",
        "hallmarking": "hallmarking",
    }
    table = table_map.get(source_type)
    if not table:
        return None
    with get_connection() as conn:
        row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (source_id,)).fetchone()
    return _row_to_dict(row, source_type, score, relevance) if row else None


def hybrid_retrieve(query: str, intent: str, limit: int = 5) -> list[dict]:
    return sqlite_hybrid_retrieve(query, intent, limit)
