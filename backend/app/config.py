from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic import ConfigDict
from pydantic_settings import BaseSettings

PROJECT_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", env_file_encoding="utf-8")

    app_env: str = "development"
    demo_mode: bool = True
    database_url: str = "sqlite:///./bis_smartassist.db"
    chroma_path: str = "./chroma_db"
    retrieval_mode: str = "hybrid"
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    llm_provider: str = "none"
    llm_api_key: str = ""
    llm_api_url: str = ""
    llm_model: str = "gpt-4o-mini"
    frontend_url: str = "http://localhost:5173"
    max_query_length: int = Field(default=800, ge=1, le=2000)

    @property
    def database_path(self) -> Path:
        if self.database_url.startswith("sqlite:///"):
            path = Path(self.database_url.replace("sqlite:///", "", 1))
            return path if path.is_absolute() else PROJECT_ROOT / path
        return PROJECT_ROOT / "bis_smartassist.db"


@lru_cache
def get_settings() -> Settings:
    return Settings()
