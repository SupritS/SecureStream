"""Application configuration management."""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""
    
    # Application
    app_name: str = "SecureStream API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    
    # CORS
    cors_origins: list[str] = ["*"]
    
    # Media Server (Ant Media / Janus)
    media_server_url: str = "http://localhost:5080"
    media_server_api_key: Optional[str] = None
    
    # WebRTC
    webrtc_stun_servers: list[str] = [
        "stun:stun.l.google.com:19302"
    ]
    webrtc_turn_servers: list[str] = []
    
    # Security
    secret_key: str = "change-me-in-production"
    token_expire_minutes: int = 30
    
    # Database
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "securestream"
    db_user: str = "postgres"
    db_password: str = "postgres"
    use_database: bool = True  # Set to False to use in-memory storage
    
    @property
    def database_url(self) -> str:
        """Construct database URL."""
        return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"
    
    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False
    )


settings = Settings()
