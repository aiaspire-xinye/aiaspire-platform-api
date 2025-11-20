"""Application configuration using Pydantic Settings"""

from typing import List, Optional
from functools import lru_cache
from pydantic_settings import BaseSettings
import boto3
import os


class Settings(BaseSettings):
    """Application settings with AWS Parameter Store support"""

    # Application
    APP_NAME: str = "AI Aspire Platform API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # Database
    DATABASE_URL: str = "postgresql://user:password@localhost/aiaspire"
    DATABASE_POOL_SIZE: int = 5
    DATABASE_MAX_OVERFLOW: int = 10

    # JWT Settings
    JWT_SECRET_KEY: str = "your-secret-key-change-in-production"
    JWT_REFRESH_SECRET_KEY: str = "your-refresh-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # AWS
    AWS_REGION: str = "us-east-1"
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    USE_PARAMETER_STORE: bool = False

    # OAuth Providers
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None

    OKTA_DOMAIN: Optional[str] = None
    OKTA_CLIENT_ID: Optional[str] = None
    OKTA_CLIENT_SECRET: Optional[str] = None
    OKTA_REDIRECT_URI: str = "http://localhost:8000/api/v1/auth/okta/callback"

    # Partner API Keys
    PARTNER_KEY_DEEPLEARNING: Optional[str] = None
    PARTNER_KEY_CHAT: Optional[str] = None
    PARTNER_KEY_VOICE: Optional[str] = None

    # Frontend URL
    FRONTEND_URL: str = "http://localhost:5173"

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = True

    def get_parameter(self, param_name: str) -> Optional[str]:
        """Get parameter from AWS Systems Manager Parameter Store"""
        if not self.USE_PARAMETER_STORE:
            return None

        try:
            ssm = boto3.client(
                'ssm',
                region_name=self.AWS_REGION,
                aws_access_key_id=self.AWS_ACCESS_KEY_ID,
                aws_secret_access_key=self.AWS_SECRET_ACCESS_KEY
            )

            response = ssm.get_parameter(
                Name=f"/aiaspire/{self.ENVIRONMENT}/{param_name}",
                WithDecryption=True
            )

            return response['Parameter']['Value']
        except Exception as e:
            print(f"Error fetching parameter {param_name}: {e}")
            return None

    def load_from_parameter_store(self):
        """Load sensitive configuration from AWS Parameter Store"""
        if self.USE_PARAMETER_STORE:
            # Override with Parameter Store values if available
            db_url = self.get_parameter("database_url")
            if db_url:
                self.DATABASE_URL = db_url

            jwt_secret = self.get_parameter("jwt_secret")
            if jwt_secret:
                self.JWT_SECRET_KEY = jwt_secret

            jwt_refresh = self.get_parameter("jwt_refresh_secret")
            if jwt_refresh:
                self.JWT_REFRESH_SECRET_KEY = jwt_refresh


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance"""
    settings = Settings()
    settings.load_from_parameter_store()
    return settings


settings = get_settings()