from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    def is_available(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def generate_answer(self, query: str, evidence: list[dict], language: str) -> str:
        raise NotImplementedError


class NoLLMProvider(LLMProvider):
    def is_available(self) -> bool:
        return False

    def generate_answer(self, query: str, evidence: list[dict], language: str) -> str:
        raise RuntimeError("LLM provider is unavailable")


class ExternalLLMProvider(NoLLMProvider):
    """Placeholder adapter. Wire a real provider here without changing app logic."""


def get_llm_provider(provider_name: str, api_key: str) -> LLMProvider:
    if provider_name == "external" and api_key:
        return ExternalLLMProvider()
    return NoLLMProvider()
