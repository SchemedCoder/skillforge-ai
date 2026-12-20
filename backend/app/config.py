"""Configuration settings for SkillForge AI backend."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = Path(os.getenv("SKILLFORGE_DATA_DIR", str(BASE_DIR / "data")))
BRONZE_DIR = DATA_DIR / "bronze"
SILVER_DIR = DATA_DIR / "silver"
GOLD_DIR = DATA_DIR / "gold"
DB_PATH = Path(os.getenv("SKILLFORGE_DB_PATH", str(GOLD_DIR / "skillforge_gold.db")))
FRONTEND_DIST_DIR = Path(
    os.getenv("SKILLFORGE_FRONTEND_DIST", str(BASE_DIR / "frontend" / "dist"))
)


@dataclass(frozen=True)
class Settings:
    app_name: str = "SkillForge AI"
    app_version: str = "1.0.0"
    llm_provider: str = os.getenv("LLM_PROVIDER", "mock").strip().lower()

    # OpenAI (optional)
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # Azure OpenAI (optional)
    azure_openai_endpoint: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    azure_openai_api_key: str = os.getenv("AZURE_OPENAI_API_KEY", "")
    azure_openai_deployment: str = os.getenv("AZURE_OPENAI_DEPLOYMENT", "")
    azure_openai_api_version: str = os.getenv(
        "AZURE_OPENAI_API_VERSION", "2024-08-01-preview"
    )

    # AWS Bedrock (optional)
    aws_region: str = os.getenv("AWS_REGION", "us-east-1")
    aws_bedrock_model_id: str = os.getenv(
        "AWS_BEDROCK_MODEL_ID", "anthropic.claude-3-5-sonnet-20241022-v2:0"
    )

    # CORS origins for local dev
    cors_origins: tuple[str, ...] = tuple(
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:8000"
        ).split(",")
        if origin.strip()
    )

    @property
    def active_provider_label(self) -> str:
        if self.llm_provider == "azure_openai" and self.azure_openai_endpoint and self.azure_openai_api_key and self.azure_openai_deployment:
            return f"azure_openai ({self.azure_openai_deployment})"
        if self.llm_provider == "openai" and self.openai_api_key:
            return f"openai ({self.openai_model})"
        if self.llm_provider == "aws_bedrock":
            return f"aws_bedrock ({self.aws_bedrock_model_id})"
        return "mock (offline demo)"


settings = Settings()
