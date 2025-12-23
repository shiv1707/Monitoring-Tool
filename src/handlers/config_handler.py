"""
Configuration Handler
Handles API requests for Azure configuration management
"""
import logging
from typing import Dict, Any
from fastapi import HTTPException
from datetime import datetime

logger = logging.getLogger(__name__)

class ConfigHandler:
    def __init__(self):
        self.config_store = {}  # In production, use secure storage

    async def save_azure_config(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Save Azure configuration"""
        try:
            # Validate required fields
            required_fields = ['clientId', 'clientSecret', 'tenantId', 'subscriptionId']
            for field in required_fields:
                if field not in config_data or not config_data[field]:
                    raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
            
            # Store configuration (in production, encrypt sensitive data)
            self.config_store['azure'] = {
                **config_data,
                'saved_at': datetime.utcnow().isoformat()
            }
            
            logger.info("Azure configuration saved successfully")
            return {
                "success": True,
                "message": "Configuration saved successfully",
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to save Azure config: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to save configuration: {str(e)}")

    async def get_azure_config(self) -> Dict[str, Any]:
        """Get Azure configuration (without secrets)"""
        try:
            config = self.config_store.get('azure', {})
            
            # Return config without sensitive data
            safe_config = {
                'tenantId': config.get('tenantId', ''),
                'subscriptionId': config.get('subscriptionId', ''),
                'resourceGroup': config.get('resourceGroup', ''),
                'saved_at': config.get('saved_at')
            }
            
            return {
                "success": True,
                "config": safe_config
            }
            
        except Exception as e:
            logger.error(f"Failed to get Azure config: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to get configuration: {str(e)}")

    async def sync_cmdb(self, background_tasks) -> Dict[str, Any]:
        """Manually trigger CMDB synchronization"""
        try:
            from datetime import datetime
            
            # In production, import and start actual CMDB service
            # For now, simulate the sync
            background_tasks.add_task(self._run_cmdb_sync)
            
            return {
                "success": True,
                "message": "CMDB synchronization triggered",
                "data": {"status": "started", "triggered_at": datetime.utcnow().isoformat()}
            }
        except Exception as e:
            logger.error(f"Error triggering CMDB sync: {str(e)}")
            raise

    async def _run_cmdb_sync(self):
        """Background task to run CMDB sync"""
        try:
            logger.info("Running CMDB synchronization in background")
            # In production, instantiate and run CMDBService
            pass
        except Exception as e:
            logger.error(f"Error in background CMDB sync: {str(e)}")

def get_config_handler() -> ConfigHandler:
    return ConfigHandler()