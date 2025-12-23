"""
PostgreSQL Configuration for AIOps Assistant
"""
import os
import logging
from typing import Optional
import asyncpg

logger = logging.getLogger(__name__)

class PostgreSQLConfig:
    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(PostgreSQLConfig, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self._setup_config()
            self._initialized = True

    def _setup_config(self):
        self.host = os.getenv("POSTGRES_HOST")
        self.port = int(os.getenv("POSTGRES_PORT", "5432"))
        self.database = os.getenv("POSTGRES_DATABASE")
        self.username = os.getenv("POSTGRES_USERNAME")
        self.password = os.getenv("POSTGRES_PASSWORD")
        self.ssl_mode = os.getenv("POSTGRES_SSL_MODE", "require")

        if not all([self.host, self.database, self.username, self.password]):
            raise ValueError("PostgreSQL configuration incomplete")

    @property
    def connection_string(self) -> str:
        return f"postgresql://{self.username}:{self.password}@{self.host}:{self.port}/{self.database}?sslmode={self.ssl_mode}"

    async def get_connection(self):
        return await asyncpg.connect(self.connection_string)

def get_postgres_config() -> PostgreSQLConfig:
    return PostgreSQLConfig()