"""
PostgreSQL Service for AIOps Assistant
Handles database operations and CMDB functionality
"""
import logging
from typing import Dict, List, Optional, Any
import asyncpg
from datetime import datetime
import sys
from pathlib import Path

# Add parent directory to path for config imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from config.postgresql import get_postgres_config

logger = logging.getLogger(__name__)

class PostgreSQLService:
    def __init__(self):
        self.config = get_postgres_config()

    async def execute_query(self, query: str, *args) -> List[Dict[str, Any]]:
        """Execute a SELECT query and return results"""
        conn = await self.config.get_connection()
        try:
            rows = await conn.fetch(query, *args)
            return [dict(row) for row in rows]
        finally:
            await conn.close()

    async def execute_command(self, command: str, *args) -> str:
        """Execute INSERT/UPDATE/DELETE and return status"""
        conn = await self.config.get_connection()
        try:
            result = await conn.execute(command, *args)
            return result
        finally:
            await conn.close()

    async def create_tables(self):
        """Create necessary tables for AIOps"""
        commands = [
            """
            CREATE TABLE IF NOT EXISTS azure_resources (
                id SERIAL PRIMARY KEY,
                resource_id VARCHAR(500) UNIQUE NOT NULL,
                name VARCHAR(255) NOT NULL,
                type VARCHAR(100) NOT NULL,
                location VARCHAR(50),
                resource_group VARCHAR(255),
                subscription_id VARCHAR(100),
                status VARCHAR(50),
                tags JSONB,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS resource_changes (
                id SERIAL PRIMARY KEY,
                resource_id VARCHAR(500) NOT NULL,
                change_type VARCHAR(50) NOT NULL,
                old_data JSONB,
                new_data JSONB,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        ]

        for command in commands:
            await self.execute_command(command)

        logger.info("Database tables created/verified")

    async def upsert_resource(self, resource: Dict[str, Any]):
        """Insert or update a resource record"""
        query = """
        INSERT INTO azure_resources (resource_id, name, type, location, resource_group, subscription_id, status, tags)
        VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
        ON CONFLICT (resource_id)
        DO UPDATE SET
            name = EXCLUDED.name,
            type = EXCLUDED.type,
            location = EXCLUDED.location,
            resource_group = EXCLUDED.resource_group,
            subscription_id = EXCLUDED.subscription_id,
            status = EXCLUDED.status,
            tags = EXCLUDED.tags,
            last_updated = CURRENT_TIMESTAMP
        """

        await self.execute_command(
            query,
            resource.get("id", ""),
            resource.get("name", ""),
            resource.get("type", ""),
            resource.get("location", ""),
            resource.get("resource_group", ""),
            resource.get("subscription_id", ""),
            resource.get("status", ""),
            resource.get("tags", {})
        )

    async def get_resources(self, resource_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get resources with optional filtering"""
        if resource_type:
            query = "SELECT * FROM azure_resources WHERE type = $1 ORDER BY name"
            return await self.execute_query(query, resource_type)
        else:
            query = "SELECT * FROM azure_resources ORDER BY name"
            return await self.execute_query(query)

def get_postgres_service() -> PostgreSQLService:
    return PostgreSQLService()