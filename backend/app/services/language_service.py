DEVANAGARI_START = "\u0900"
DEVANAGARI_END = "\u097f"


def detect_language(text: str, selected: str | None = None) -> str:
    if selected in {"en", "hi"}:
        return selected
    devanagari_count = sum(1 for char in text if DEVANAGARI_START <= char <= DEVANAGARI_END)
    return "hi" if devanagari_count >= 2 else "en"


def safe_refusal(language: str) -> str:
    if language == "hi":
        return "मैं उपलब्ध BIS ज्ञान आधार से इसकी पुष्टि नहीं कर सका। मैं अनुमान नहीं लगाना चाहता। कृपया अधिक विवरण दें या आधिकारिक BIS स्रोत देखें।"
    return "I couldn't verify this from the official BIS information available in my knowledge base. I don't want to guess. Please provide more details or check the official BIS source."
