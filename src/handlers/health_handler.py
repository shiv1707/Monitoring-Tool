"""
Health Handler
Handles API requests for system health and monitoring
"""
import logging
from typing import Dict, Any
from fastapi import HTTPException
from datetime import datetime
import sys
from pathlib import Path

# Add services directory to path
services_path = Path(__file__).parent.parent / "services"
sys.path.insert(0, str(services_path))

logger = logging.getLogger(__name__)

class HealthHandler:
    def __init__(self):
        pass

    async def get_api_health(self) -> Dict[str, Any]:
        """Get API health status"""
        try:
            return {
                "status": "healthy",
                "timestamp": datetime.utcnow().isoformat(),
                "version": "1.0.0",
                "components": {
                    "api": "healthy",
                    "logging": "healthy"
                }
            }
        except Exception as e:
            logger.error(f"Failed to get API health: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Health check failed: {str(e)}")

    async def get_system_info(self) -> Dict[str, Any]:
        """Get system information"""
        try:
            import platform
            import psutil
            
            return {
                "system": {
                    "platform": platform.platform(),
                    "python_version": platform.python_version(),
                    "cpu_count": psutil.cpu_count(),
                    "memory_total": psutil.virtual_memory().total,
                    "memory_available": psutil.virtual_memory().available
                },
                "timestamp": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Failed to get system info: {str(e)}")
            raise HTTPException(status_code=500, detail=f"System info failed: {str(e)}")

def get_health_handler() -> HealthHandler:
    return HealthHandler()