"""
Configuration settings for the wallet API application
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # Database
    database_url: str = "sqlite:///./wallet_api.db"
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # Webhook
    webhook_secret: str = "your-webhook-secret"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # App settings
    app_name: str = "Real-Time Financial Transactions & Wallet API"
    app_version: str = "1.0.0"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings():
    return Settings()
