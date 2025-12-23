"""
Configuration management for AIOps Assistant
Uses Pydantic Settings for environment variable handling
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # Azure Authentication
    azure_subscription_id: str
    azure_tenant_id: str
    azure_client_id: Optional[str] = None
    azure_client_secret: Optional[str] = None

    # Application Insights
    appinsights_connection_string: str

    # Log Analytics
    log_workspace_id: str

    # PostgreSQL Database
    postgres_host: str = "localhost"
    postgres_port: int = 5432
    postgres_database: str = "aiops_database"
    postgres_username: str
    postgres_password: str
    postgres_ssl_mode: str = "require"

    # Azure Storage
    storage_connection_string: str
    storage_container_logs: str = "logs"
    storage_container_alerts: str = "alerts"
    storage_container_metrics: str = "metrics"

    # Azure Event Hub
    eventhub_connection_string: str
    eventhub_name: str = "aiops-events"
    eventhub_consumer_group: str = "$Default"

    # Azure Search
    search_endpoint: str
    search_api_key: str
    search_index_name: str = "aiops-knowledge"

    # Azure OpenAI
    openai_endpoint: str
    openai_api_key: str
    openai_deployment_name: str = "gpt-4"

    # Application Settings
    app_name: str = "AIOps Assistant"
    app_version: str = "1.0.0"
    debug: bool = False
    port: int = 8000

    # Security
    jwt_secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    @property
    def database_url(self) -> str:
        """Construct PostgreSQL connection URL"""
        return (
            f"postgresql://{self.postgres_username}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_database}"
            f"?sslmode={self.postgres_ssl_mode}"
        )

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

# Global settings instance
settings = Settings()