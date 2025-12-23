"""
Storage Service for AIOps Assistant
Handles blob storage operations for logs, metrics, and artifacts
"""
import logging
import json
from typing import Dict, Any, List, Optional, BinaryIO
from datetime import datetime
import asyncio
import sys
from pathlib import Path

# Add parent directory to path for config imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from config.storage import get_storage_config

logger = logging.getLogger(__name__)

class StorageService:
    def __init__(self):
        self.config = get_storage_config()
        self.blob_client = self.config.get_blob_service_client()

    async def upload_log(self, log_data: Dict[str, Any], filename: Optional[str] = None) -> str:
        """Upload log data to logs container"""
        if not filename:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"log_{timestamp}.json"

        return await self._upload_json(self.config.container_logs, filename, log_data)

    async def upload_metric(self, metric_data: Dict[str, Any], filename: Optional[str] = None) -> str:
        """Upload metric data to metrics container"""
        if not filename:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"metric_{timestamp}.json"

        return await self._upload_json(self.config.container_metrics, filename, metric_data)

    async def upload_alert(self, alert_data: Dict[str, Any], filename: Optional[str] = None) -> str:
        """Upload alert data to alerts container"""
        if not filename:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"alert_{timestamp}.json"

        return await self._upload_json(self.config.container_alerts, filename, alert_data)

    async def upload_operation(self, operation_data: Dict[str, Any], filename: Optional[str] = None) -> str:
        """Upload operation data to operations container"""
        if not filename:
            timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
            filename = f"operation_{timestamp}.json"

        return await self._upload_json(self.config.container_operations, filename, operation_data)

    async def _upload_json(self, container_name: str, filename: str, data: Dict[str, Any]) -> str:
        """Upload JSON data to specified container"""
        try:
            # Add timestamp and metadata
            upload_data = {
                "uploaded_at": datetime.utcnow().isoformat(),
                "filename": filename,
                "data": data
            }

            blob_client = self.blob_client.get_blob_client(
                container=container_name,
                blob=filename
            )

            json_data = json.dumps(upload_data, indent=2)
            blob_client.upload_blob(json_data, overwrite=True)

            blob_url = blob_client.url
            logger.info(f"Uploaded {filename} to {container_name}")
            return blob_url

        except Exception as e:
            logger.error(f"Failed to upload {filename}: {str(e)}")
            raise

    async def upload_file(self, container_name: str, filename: str, file_data: BinaryIO) -> str:
        """Upload file data to specified container"""
        try:
            blob_client = self.blob_client.get_blob_client(
                container=container_name,
                blob=filename
            )

            blob_client.upload_blob(file_data, overwrite=True)

            blob_url = blob_client.url
            logger.info(f"Uploaded file {filename} to {container_name}")
            return blob_url

        except Exception as e:
            logger.error(f"Failed to upload file {filename}: {str(e)}")
            raise

    async def download_blob(self, container_name: str, blob_name: str) -> Dict[str, Any]:
        """Download and parse JSON blob"""
        try:
            blob_client = self.blob_client.get_blob_client(
                container=container_name,
                blob=blob_name
            )

            blob_data = blob_client.download_blob().readall()
            return json.loads(blob_data.decode('utf-8'))

        except Exception as e:
            logger.error(f"Failed to download {blob_name}: {str(e)}")
            raise

    async def list_blobs(self, container_name: str, prefix: Optional[str] = None) -> List[str]:
        """List blobs in container with optional prefix filter"""
        try:
            container_client = self.blob_client.get_container_client(container_name)
            blobs = container_client.list_blobs(name_starts_with=prefix)
            return [blob.name for blob in blobs]

        except Exception as e:
            logger.error(f"Failed to list blobs in {container_name}: {str(e)}")
            raise

    async def ensure_containers_exist(self):
        """Create containers if they don't exist"""
        containers = [
            self.config.container_logs,
            self.config.container_alerts,
            self.config.container_metrics,
            self.config.container_operations
        ]

        for container_name in containers:
            try:
                container_client = self.blob_client.get_container_client(container_name)
                if not container_client.exists():
                    container_client.create_container()
                    logger.info(f"Created container: {container_name}")
                else:
                    logger.debug(f"Container already exists: {container_name}")
            except Exception as e:
                logger.error(f"Failed to check/create container {container_name}: {str(e)}")
                raise

def get_storage_service() -> StorageService:
    return StorageService()