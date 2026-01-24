from functools import lru_cache
from pydantic import AnyHttpUrl, Field, field_validator, ConfigDict
from pydantic_settings import BaseSettings
from typing import List, Dict

class Settings(BaseSettings):
    model_config = ConfigDict(
        case_sensitive=False,
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"  # Allow extra environment variables
    )
    app_name: str = "AI Resume Screening Platform"
    app_version: str = "1.0.0"
    api_prefix: str = "/api/v1"
    environment: str = "dev"
    log_level: str = "INFO"
    
    # Server configuration
    server_host: str = "0.0.0.0"
    server_port: int = 8000
    server_reload: bool = True

    database_url: str = "sqlite+aiosqlite:///./data/app.db"
    redis_url: str = "redis://localhost:6379/0"
    
    # Celery configuration
    celery_task_time_limit: int = 1800  # 30 minutes
    celery_task_soft_time_limit: int = 1500  # 25 minutes
    celery_timezone: str = "UTC"

    gemini_api_key: str = ""
    # Default to a free model; env can override
    gemini_model: str = "models/gemini-2.5-flash"
    gemini_api_base_url: str = "https://generativelanguage.googleapis.com/v1beta"
    gemini_timeout_seconds: int = 30
    gemini_max_retries: int = 2

    # CORS configuration
    cors_origins: List[str] = ["*"]
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = ["*"]
    cors_allow_headers: List[str] = ["*"]
    
    # File upload configuration
    max_upload_size_mb: int = 10
    allowed_file_extensions: List[str] = [".pdf", ".docx", ".doc", ".txt"]

    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    notification_from_email: str = "noreply@platform.local"

    skill_weight: float = Field(default=0.4, alias="weight_skill")
    experience_weight: float = Field(default=0.3, alias="weight_experience")
    education_weight: float = Field(default=0.1, alias="weight_education")
    keyword_weight: float = Field(default=0.2, alias="weight_keyword")

    tfidf_max_features: int = 5000
    tfidf_min_df: int = 2
    tfidf_max_df: float = 0.85
    language: str = Field(default="en", alias="default_language")

    @field_validator("skill_weight", "experience_weight", "education_weight", "keyword_weight", mode="before")
    @classmethod
    def validate_weights(cls, v) -> float:
        if isinstance(v, str):
            v = float(v)
        if v < 0:
            raise ValueError("Weights must be non-negative")
        return v

    @field_validator("gemini_api_key", mode="before")
    @classmethod
    def sanitize_gemini_key(cls, v: str) -> str:
        # Strip surrounding quotes and whitespace if present
        if isinstance(v, str):
            v = v.strip()
            if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
                v = v[1:-1]
        return v

    @field_validator("gemini_model", mode="before")
    @classmethod
    def sanitize_gemini_model(cls, v: str) -> str:
        # Normalize model id: add "models/" prefix if not present, remove quotes
        if isinstance(v, str):
            v = v.strip()
            if (v.startswith('"') and v.endswith('"')) or (v.startswith("'") and v.endswith("'")):
                v = v[1:-1]
            # Ensure models/ prefix is present for API compatibility
            if v and not v.startswith("models/"):
                v = f"models/{v}"
        # Fallback to free model if empty
        if not v:
            v = "models/gemini-2.5-flash"
        return v

    @property
    def weight_vector(self) -> Dict[str, float]:
        return {
            "skill": self.skill_weight,
            "experience": self.experience_weight,
            "education": self.education_weight,
            "keyword": self.keyword_weight,
        }

@lru_cache
def get_settings() -> Settings:
    return Settings()
