"""
CMDB (Configuration Management Database) Service for AIOps Assistant
Synchronizes Azure resource configurations to PostgreSQL database
Runs on a scheduled basis to maintain up-to-date resource inventory
"""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
import json
import os
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from azure.mgmt.resourcegraph import ResourceGraphClient
from azure.identity import DefaultAzureCredential
import asyncpg

logger = logging.getLogger(__name__)

class CMDBService:
    """
    Configuration Management Database service for Azure resources
    Discovers, tracks, and maintains Azure resource configurations
    """
    
    def __init__(self):
        """Initialize CMDB service with Azure and database clients"""
        self.credential = DefaultAzureCredential()
        self.subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
        
        # Database configuration
        self.db_host = os.getenv("POSTGRES_HOST", "localhost")
        self.db_port = int(os.getenv("POSTGRES_PORT", "5432"))
        self.db_name = os.getenv("POSTGRES_DATABASE", "aiops_database")
        self.db_user = os.getenv("POSTGRES_USERNAME")
        self.db_password = os.getenv("POSTGRES_PASSWORD")
        self.db_ssl_mode = os.getenv("POSTGRES_SSL_MODE", "require")
        
        # Build connection strings
        self.database_url = (
            f"postgresql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
            f"?sslmode={self.db_ssl_mode}"
        )
        
        self.async_database_url = (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
            f"?ssl={self.db_ssl_mode}"
        )
        
        # Initialize clients
        self.resource_graph_client = ResourceGraphClient(credential=self.credential)
        self.engine = None
        self.async_engine = None
        
        # Sync statistics
        self.last_sync_time = None
        self.last_sync_duration = None
        self.resources_synced = 0
        self.sync_errors = 0
        
        logger.info("CMDB Service initialized")
    
    async def initialize_database(self):
        """Initialize database connection and create tables if needed"""
        try:
            # Create async engine
            self.async_engine = create_async_engine(self.async_database_url, echo=False)
            
            # Create tables using raw SQL for simplicity
            await self.create_tables()
            
            logger.info("Database initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing database: {str(e)}")
            raise
    
    async def create_tables(self):
        """Create CMDB tables if they don't exist"""
        try:
            # Connect using asyncpg directly for DDL operations
            conn = await asyncpg.connect(
                host=self.db_host,
                port=self.db_port,
                database=self.db_name,
                user=self.db_user,
                password=self.db_password,
                ssl=self.db_ssl_mode if self.db_ssl_mode != "disable" else False
            )
            
            # Resources table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS azure_resources (
                    id VARCHAR(500) PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    type VARCHAR(100) NOT NULL,
                    location VARCHAR(50),
                    resource_group VARCHAR(100),
                    subscription_id VARCHAR(50),
                    provisioning_state VARCHAR(50),
                    tags JSONB DEFAULT '{}',
                    properties JSONB DEFAULT '{}',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            
            # Resource relationships table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS resource_relationships (
                    id SERIAL PRIMARY KEY,
                    source_resource_id VARCHAR(500) REFERENCES azure_resources(id),
                    target_resource_id VARCHAR(500) REFERENCES azure_resources(id),
                    relationship_type VARCHAR(50),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            
            # Resource history table for change tracking
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS resource_history (
                    id SERIAL PRIMARY KEY,
                    resource_id VARCHAR(500) REFERENCES azure_resources(id),
                    change_type VARCHAR(20),
                    old_values JSONB,
                    new_values JSONB,
                    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );
            """)
            
            # Sync status table
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS sync_status (
                    id SERIAL PRIMARY KEY,
                    sync_started_at TIMESTAMP,
                    sync_completed_at TIMESTAMP,
                    resources_processed INTEGER DEFAULT 0,
                    errors_encountered INTEGER DEFAULT 0,
                    status VARCHAR(20) DEFAULT 'running'
                );
            """)
            
            # Create indexes for better performance
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_resources_type ON azure_resources(type);")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_resources_rg ON azure_resources(resource_group);")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_resources_location ON azure_resources(location);")
            await conn.execute("CREATE INDEX IF NOT EXISTS idx_resources_updated ON azure_resources(updated_at);")
            
            await conn.close()
            logger.info("Database tables created/verified successfully")
            
        except Exception as e:
            logger.error(f"Error creating database tables: {str(e)}")
            raise
    
    async def discover_azure_resources(self) -> List[Dict[str, Any]]:
        """Discover all Azure resources using Resource Graph"""
        try:
            # Comprehensive resource query
            query = """
            Resources
            | project 
                id,
                name,
                type,
                location,
                resourceGroup,
                subscriptionId,
                tags,
                properties,
                kind,
                sku,
                identity,
                zones
            | order by type, name
            """
            
            request = {
                "query": query,
                "subscriptions": [self.subscription_id]
            }
            
            response = self.resource_graph_client.resources(request)
            
            # Process and normalize resource data
            resources = []
            for resource in response.data:
                normalized_resource = {
                    "id": resource.get("id", ""),
                    "name": resource.get("name", ""),
                    "type": resource.get("type", ""),
                    "location": resource.get("location", ""),
                    "resource_group": resource.get("resourceGroup", ""),
                    "subscription_id": resource.get("subscriptionId", ""),
                    "provisioning_state": resource.get("properties", {}).get("provisioningState", "Unknown"),
                    "tags": resource.get("tags", {}),
                    "properties": {
                        "kind": resource.get("kind"),
                        "sku": resource.get("sku"),
                        "identity": resource.get("identity"),
                        "zones": resource.get("zones"),
                        "full_properties": resource.get("properties", {})
                    }
                }
                resources.append(normalized_resource)
            
            logger.info(f"Discovered {len(resources)} Azure resources")
            return resources
            
        except Exception as e:
            logger.error(f"Error discovering Azure resources: {str(e)}")
            raise
    
    async def sync_resource_to_database(self, resource: Dict[str, Any]) -> bool:
        """Sync a single resource to the database"""
        try:
            conn = await asyncpg.connect(
                host=self.db_host,
                port=self.db_port,
                database=self.db_name,
                user=self.db_user,
                password=self.db_password,
                ssl=self.db_ssl_mode if self.db_ssl_mode != "disable" else False
            )
            
            # Check if resource exists
            existing = await conn.fetchrow(
                "SELECT * FROM azure_resources WHERE id = $1",
                resource["id"]
            )
            
            current_time = datetime.utcnow()
            
            if existing:
                # Update existing resource
                await conn.execute("""
                    UPDATE azure_resources 
                    SET name = $2, type = $3, location = $4, resource_group = $5,
                        subscription_id = $6, provisioning_state = $7, tags = $8,
                        properties = $9, updated_at = $10, last_seen = $11
                    WHERE id = $1
                """, 
                    resource["id"],
                    resource["name"],
                    resource["type"],
                    resource["location"],
                    resource["resource_group"],
                    resource["subscription_id"],
                    resource["provisioning_state"],
                    json.dumps(resource["tags"]),
                    json.dumps(resource["properties"]),
                    current_time,
                    current_time
                )
                
                # Record change in history if properties changed
                if (existing["properties"] != json.dumps(resource["properties"]) or 
                    existing["provisioning_state"] != resource["provisioning_state"]):
                    
                    await conn.execute("""
                        INSERT INTO resource_history 
                        (resource_id, change_type, old_values, new_values, changed_at)
                        VALUES ($1, $2, $3, $4, $5)
                    """,
                        resource["id"],
                        "updated",
                        json.dumps({
                            "provisioning_state": existing["provisioning_state"],
                            "properties": existing["properties"]
                        }),
                        json.dumps({
                            "provisioning_state": resource["provisioning_state"],
                            "properties": resource["properties"]
                        }),
                        current_time
                    )
            else:
                # Insert new resource
                await conn.execute("""
                    INSERT INTO azure_resources 
                    (id, name, type, location, resource_group, subscription_id,
                     provisioning_state, tags, properties, created_at, updated_at, last_seen)
                    VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12)
                """,
                    resource["id"],
                    resource["name"],
                    resource["type"],
                    resource["location"],
                    resource["resource_group"],
                    resource["subscription_id"],
                    resource["provisioning_state"],
                    json.dumps(resource["tags"]),
                    json.dumps(resource["properties"]),
                    current_time,
                    current_time,
                    current_time
                )
                
                # Record creation in history
                await conn.execute("""
                    INSERT INTO resource_history 
                    (resource_id, change_type, new_values, changed_at)
                    VALUES ($1, $2, $3, $4)
                """,
                    resource["id"],
                    "created",
                    json.dumps(resource),
                    current_time
                )
            
            await conn.close()
            return True
            
        except Exception as e:
            logger.error(f"Error syncing resource {resource.get('id', 'unknown')}: {str(e)}")
            return False
    
    async def mark_deleted_resources(self, current_resource_ids: List[str]):
        """Mark resources that are no longer found in Azure as deleted"""
        try:
            conn = await asyncpg.connect(
                host=self.db_host,
                port=self.db_port,
                database=self.db_name,
                user=self.db_user,
                password=self.db_password,
                ssl=self.db_ssl_mode if self.db_ssl_mode != "disable" else False
            )
            
            # Find resources in database but not in current scan
            existing_ids = await conn.fetch(
                "SELECT id FROM azure_resources WHERE last_seen < $1",
                datetime.utcnow() - timedelta(hours=1)
            )
            
            deleted_count = 0
            for row in existing_ids:
                resource_id = row["id"]
                if resource_id not in current_resource_ids:
                    # Mark as deleted in history
                    await conn.execute("""
                        INSERT INTO resource_history 
                        (resource_id, change_type, changed_at)
                        VALUES ($1, $2, $3)
                    """,
                        resource_id,
                        "deleted",
                        datetime.utcnow()
                    )
                    
                    # Remove from main table
                    await conn.execute(
                        "DELETE FROM azure_resources WHERE id = $1",
                        resource_id
                    )
                    deleted_count += 1
            
            await conn.close()
            logger.info(f"Marked {deleted_count} resources as deleted")
            
        except Exception as e:
            logger.error(f"Error marking deleted resources: {str(e)}")
    
    async def sync_resources(self):
        """Main method to sync all Azure resources to CMDB"""
        sync_start_time = datetime.utcnow()
        self.resources_synced = 0
        self.sync_errors = 0
        
        try:
            logger.info("Starting CMDB synchronization...")
            
            # Initialize database
            await self.initialize_database()
            
            # Record sync start
            conn = await asyncpg.connect(
                host=self.db_host,
                port=self.db_port,
                database=self.db_name,
                user=self.db_user,
                password=self.db_password,
                ssl=self.db_ssl_mode if self.db_ssl_mode != "disable" else False
            )
            
            sync_id = await conn.fetchval("""
                INSERT INTO sync_status (sync_started_at, status)
                VALUES ($1, $2) RETURNING id
            """, sync_start_time, "running")
            
            await conn.close()
            
            # Discover resources
            resources = await self.discover_azure_resources()
            current_resource_ids = [r["id"] for r in resources]
            
            # Sync each resource
            for resource in resources:
                success = await self.sync_resource_to_database(resource)
                if success:
                    self.resources_synced += 1
                else:
                    self.sync_errors += 1
            
            # Mark deleted resources
            await self.mark_deleted_resources(current_resource_ids)
            
            # Update sync status
            sync_end_time = datetime.utcnow()
            self.last_sync_time = sync_end_time
            self.last_sync_duration = (sync_end_time - sync_start_time).total_seconds()
            
            conn = await asyncpg.connect(
                host=self.db_host,
                port=self.db_port,
                database=self.db_name,
                user=self.db_user,
                password=self.db_password,
                ssl=self.db_ssl_mode if self.db_ssl_mode != "disable" else False
            )
            
            await conn.execute("""
                UPDATE sync_status 
                SET sync_completed_at = $1, resources_processed = $2, 
                    errors_encountered = $3, status = $4
                WHERE id = $5
            """, sync_end_time, self.resources_synced, self.sync_errors, "completed", sync_id)
            
            await conn.close()
            
            logger.info(f"CMDB sync completed: {self.resources_synced} resources synced, "
                       f"{self.sync_errors} errors, duration: {self.last_sync_duration:.2f}s")
            
        except Exception as e:
            logger.error(f"Error in CMDB synchronization: {str(e)}")
            self.sync_errors += 1
            raise
    
    def get_sync_status(self) -> Dict[str, Any]:
        """Get current synchronization status"""
        return {
            "last_sync_time": self.last_sync_time.isoformat() if self.last_sync_time else None,
            "last_sync_duration_seconds": self.last_sync_duration,
            "resources_synced": self.resources_synced,
            "sync_errors": self.sync_errors,
            "is_initialized": self.async_engine is not None
        }

async def run_cmdb_sync():
    """Run CMDB synchronization with environment configuration"""
    logger.info("Starting CMDB synchronization from environment configuration")
    
    try:
        cmdb = CMDBService()
        await cmdb.sync_resources()
        logger.info("CMDB synchronization completed successfully")
    except Exception as e:
        logger.error(f"CMDB synchronization failed: {str(e)}")
        raise

# For testing and scheduled execution
if __name__ == "__main__":
    async def main():
        await run_cmdb_sync()
    
    asyncio.run(main())