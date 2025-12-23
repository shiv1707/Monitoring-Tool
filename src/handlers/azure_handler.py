"""
Azure Resource Handler
Handles API requests for Azure resource operations
"""
import logging
from typing import Dict, List, Optional, Any
from fastapi import HTTPException
import sys
from pathlib import Path

# Add services directory to path
services_path = Path(__file__).parent.parent / "services"
sys.path.insert(0, str(services_path))

from azure_resource_service import AzureResourceService

logger = logging.getLogger(__name__)

class AzureResourceHandler:
    def __init__(self):
        self.azure_service = AzureResourceService()

    async def get_account_overview(self) -> Dict[str, Any]:
        """Handle account overview request"""
        try:
            return await self.azure_service.get_account_overview()
        except Exception as e:
            logger.error(f"Failed to get account overview: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to get Azure overview: {str(e)}")

    async def get_health_status(self) -> Dict[str, Any]:
        """Handle health status request"""
        try:
            return await self.azure_service.get_health_status()
        except Exception as e:
            logger.error(f"Failed to get health status: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to get Azure health: {str(e)}")

    async def get_resources(self, subscription_id: Optional[str] = None, resource_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Handle resources list request"""
        try:
            return await self.azure_service.get_resources(subscription_id, resource_type)
        except Exception as e:
            logger.error(f"Failed to get resources: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to get Azure resources: {str(e)}")

def get_azure_handler() -> AzureResourceHandler:
    return AzureResourceHandler()