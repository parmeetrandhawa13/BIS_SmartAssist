import re
from enum import Enum


class Intent(str, Enum):
    STANDARD_SEARCH = "STANDARD_SEARCH"
    PRODUCT_TO_STANDARD = "PRODUCT_TO_STANDARD"
    QCO = "QCO"
    CERTIFICATION = "CERTIFICATION"
    HALLMARKING = "HALLMARKING"
    CONSUMER_COMPLAINT = "CONSUMER_COMPLAINT"
    FAQ = "FAQ"
    GENERAL_BIS = "GENERAL_BIS"
    OUT_OF_SCOPE = "OUT_OF_SCOPE"


STANDARD_RE = re.compile(r"\bIS\s*[-:]?\s*\d{2,5}(?:\s*[-/]\s*\d{1,4})?\b", re.IGNORECASE)


def extract_standard_number(text: str) -> str | None:
    match = STANDARD_RE.search(text)
    if not match:
        return None
    normalized = re.sub(r"\s+", " ", match.group(0).upper().replace(" :", " "))
    normalized = re.sub(r"IS\s*[-:]?\s*", "IS ", normalized)
    normalized = re.sub(r"\s*-\s*", "-", normalized)
    return normalized


def detect_intent(text: str) -> Intent:
    q = text.lower()
    if extract_standard_number(text):
        return Intent.STANDARD_SEARCH

    out_scope = ["weather", "capital of", "movie", "song", "cricket score", "stock price", "recipe", "joke"]
    if any(word in q for word in out_scope):
        return Intent.OUT_OF_SCOPE

    hallmark_words = ["hallmark", "huid", "gold", "jewellery", "jewelry", "सोना", "हॉलमार्क", "असली"]
    if any(word in q for word in hallmark_words):
        return Intent.HALLMARKING

    product_words = ["manufacture", "manufacturer", "product", "make", "factory", "standard applies", "which standard", "kettle", "cement", "aggregate"]
    if any(word in q for word in product_words):
        return Intent.PRODUCT_TO_STANDARD

    cert_words = ["certification", "certified", "isi mark", "license", "licence", "registration", "crs", "fmcs", "प्रमाण"]
    if any(word in q for word in cert_words):
        return Intent.CERTIFICATION

    qco_words = ["qco", "quality control order", "mandatory", "compulsory", "notified", "अनिवार्य"]
    if any(word in q for word in qco_words):
        return Intent.QCO

    complaint_words = ["complaint", "consumer", "grievance", "fake", "duplicate", "शिकायत", "उपभोक्ता"]
    if any(word in q for word in complaint_words):
        return Intent.CONSUMER_COMPLAINT

    bis_words = ["bis", "indian standard", "standard", "bureau of indian standards", "मानक"]
    if any(word in q for word in bis_words):
        return Intent.GENERAL_BIS

    return Intent.OUT_OF_SCOPE
