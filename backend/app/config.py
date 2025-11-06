"""Configuration management using Pydantic Settings."""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore"
    )
    
    # Database
    database_url: str = Field(
        default="sqlite:///./toll_system.db",
        description="Database connection URL"
    )
    
    # Application
    app_env: str = Field(default="development")
    debug: bool = Field(default=True)
    log_level: str = Field(default="INFO")
    secret_key: str = Field(default="change-this-secret-key")
    
    # Server
    host: str = Field(default="0.0.0.0")
    port: int = Field(default=8000)
    workers: int = Field(default=4)
    
    # ANPR Detection
    yolo_model_path: str = Field(default="yolov8n.pt")
    yolo_confidence_threshold: float = Field(default=0.5)
    ocr_confidence_threshold: float = Field(default=0.6)
    dedupe_seconds: int = Field(default=300)
    trip_max_hours: int = Field(default=24)
    
    # Toll Rates
    default_rate_per_km: float = Field(default=2.0)
    car_rate_per_km: float = Field(default=2.5)
    truck_rate_per_km: float = Field(default=5.0)
    motorbike_rate_per_km: float = Field(default=1.5)
    
    # CORS
    cors_origins: List[str] = Field(
        default=["http://localhost:3000", "http://localhost:8000"]
    )
    
    # Upload
    max_upload_size: int = Field(default=10485760)  # 10MB
    allowed_extensions: List[str] = Field(default=[".jpg", ".jpeg", ".png"])
    
    # Camera
    rtsp_timeout: int = Field(default=10)
    frame_skip: int = Field(default=5)
    
    @property
    def is_production(self) -> bool:
        """Check if running in production environment."""
        return self.app_env.lower() == "production"


# Global settings instance
settings = Settings()
