"""
Data Handler
Handles API requests for data operations (PostgreSQL, EventHub, Storage)
"""
import logging
from typing import Dict, List, Optional, Any
from fastapi import HTTPException
import sys
from pathlib import Path

# Add services directory to path
services_path = Path(__file__).parent.parent / "services"
sys.path.insert(0, str(services_path))

from postgres_service import PostgreSQLService
from eventhub_service import EventHubService
from storage_service import StorageService

logger = logging.getLogger(__name__)

class DataHandler:
    def __init__(self):
        self.postgres_service = PostgreSQLService()
        self.eventhub_service = EventHubService()
        self.storage_service = StorageService()

    async def store_resource_data(self, resources: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Store resource data in PostgreSQL"""
        try:
            count = 0
            for resource in resources:
                await self.postgres_service.upsert_resource(resource)
                count += 1
            
            return {"stored_count": count, "message": f"Stored {count} resources"}
        except Exception as e:
            logger.error(f"Failed to store resource data: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to store data: {str(e)}")

    async def get_stored_resources(self, resource_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get stored resources from PostgreSQL"""
        try:
            return await self.postgres_service.get_resources(resource_type)
        except Exception as e:
            logger.error(f"Failed to get stored resources: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to get stored data: {str(e)}")

    async def send_event(self, event_data: Dict[str, Any], event_type: str = "api_event") -> Dict[str, Any]:
        """Send event to EventHub"""
        try:
            await self.eventhub_service.send_event(event_data, event_type)
            return {"message": "Event sent successfully", "event_type": event_type}
        except Exception as e:
            logger.error(f"Failed to send event: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to send event: {str(e)}")

    async def upload_data(self, data: Dict[str, Any], data_type: str = "general") -> Dict[str, Any]:
        """Upload data to blob storage"""
        try:
            if data_type == "log":
                url = await self.storage_service.upload_log(data)
            elif data_type == "metric":
                url = await self.storage_service.upload_metric(data)
            elif data_type == "alert":
                url = await self.storage_service.upload_alert(data)
            elif data_type == "operation":
                url = await self.storage_service.upload_operation(data)
            else:
                raise ValueError(f"Unsupported data type: {data_type}")
            
            return {"message": "Data uploaded successfully", "url": url, "data_type": data_type}
        except Exception as e:
            logger.error(f"Failed to upload data: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to upload data: {str(e)}")

    async def initialize_database(self) -> Dict[str, Any]:
        """Initialize database tables"""
        try:
            await self.postgres_service.create_tables()
            return {"message": "Database initialized successfully"}
        except Exception as e:
            logger.error(f"Failed to initialize database: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to initialize database: {str(e)}")

    async def initialize_storage(self) -> Dict[str, Any]:
        """Initialize storage containers"""
        try:
            await self.storage_service.ensure_containers_exist()
            return {"message": "Storage containers initialized successfully"}
        except Exception as e:
            logger.error(f"Failed to initialize storage: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to initialize storage: {str(e)}")

def get_data_handler() -> DataHandler:
    return DataHandler()