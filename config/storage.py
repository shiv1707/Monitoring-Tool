"""
Storage Account Configuration for AIOps Assistant
"""
import os
import logging
from typing import Optional
from azure.storage.blob import BlobServiceClient
from azure.identity import DefaultAzureCredential

logger = logging.getLogger(__name__)

class StorageConfig:
    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(StorageConfig, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self._setup_config()
            self._initialized = True

    def _setup_config(self):
        self.connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
        self.account_name = os.getenv("AZURE_STORAGE_ACCOUNT_NAME")
        self.container_logs = os.getenv("STORAGE_CONTAINER_LOGS", "logs")
        self.container_alerts = os.getenv("STORAGE_CONTAINER_ALERTS", "alerts")
        self.container_metrics = os.getenv("STORAGE_CONTAINER_METRICS", "metrics")
        self.container_operations = os.getenv("STORAGE_CONTAINER_OPERATIONS", "operations")

        if not self.connection_string and not self.account_name:
            raise ValueError("Either AZURE_STORAGE_CONNECTION_STRING or AZURE_STORAGE_ACCOUNT_NAME is required")

    def get_blob_service_client(self) -> BlobServiceClient:
        if self.connection_string:
            return BlobServiceClient.from_connection_string(self.connection_string)
        else:
            account_url = f"https://{self.account_name}.blob.core.windows.net"
            return BlobServiceClient(
                account_url=account_url,
                credential=DefaultAzureCredential()
            )

def get_storage_config() -> StorageConfig:
    return StorageConfig()