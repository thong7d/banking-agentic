from functools import lru_cache
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OLLAMA_BASE_URL: str
    OLLAMA_MODEL: str
    INTENT_API_URL: str

    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()
