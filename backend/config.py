from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./underwriting.db"

    # LLM Provider: "claude" | "openai" | "ollama"
    llm_provider: str = "claude"
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3:8b"

    # ML Model Checkpoints
    credit_risk_checkpoint: str = "backend/ml/checkpoints/credit_risk_best.pt"
    fraud_checkpoint: str = "backend/ml/checkpoints/fraud_autoencoder_best.pt"
    fraud_threshold_file: str = "backend/ml/checkpoints/fraud_threshold.json"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: List[str] = ["http://localhost:5173"]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
