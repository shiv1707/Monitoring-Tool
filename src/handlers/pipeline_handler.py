"""
Pipeline Handler
Handles API requests for pipeline management and monitoring
"""
import logging
from typing import Dict, Any, List
from fastapi import HTTPException
from datetime import datetime
import sys
from pathlib import Path

# Add services directory to path
services_path = Path(__file__).parent.parent / "services"
sys.path.insert(0, str(services_path))

from postgres_service import PostgreSQLService

logger = logging.getLogger(__name__)

class PipelineHandler:
    def __init__(self):
        self.postgres_service = PostgreSQLService()
        self.pipeline_status = {
            "running": False,
            "last_run": None,
            "stats": {
                "processed_count": 0,
                "error_count": 0
            }
        }

    async def get_pipeline_status(self) -> Dict[str, Any]:
        """Get current pipeline status"""
        try:
            # In production, get actual status from ingestion service
            return {
                "success": True,
                "status": self.pipeline_status
            }
        except Exception as e:
            logger.error(f"Failed to get pipeline status: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to get pipeline status: {str(e)}")

    async def start_pipeline(self) -> Dict[str, Any]:
        """Start the data ingestion pipeline"""
        try:
            # In production, actually start the ingestion service
            self.pipeline_status["running"] = True
            self.pipeline_status["last_run"] = datetime.utcnow().isoformat()
            
            logger.info("Pipeline started")
            return {
                "success": True,
                "message": "Pipeline started successfully",
                "status": self.pipeline_status
            }
        except Exception as e:
            logger.error(f"Failed to start pipeline: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to start pipeline: {str(e)}")

    async def stop_pipeline(self) -> Dict[str, Any]:
        """Stop the data ingestion pipeline"""
        try:
            # In production, actually stop the ingestion service
            self.pipeline_status["running"] = False
            
            logger.info("Pipeline stopped")
            return {
                "success": True,
                "message": "Pipeline stopped successfully",
                "status": self.pipeline_status
            }
        except Exception as e:
            logger.error(f"Failed to stop pipeline: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to stop pipeline: {str(e)}")

    async def get_pipeline_logs(self, limit: int = 50) -> Dict[str, Any]:
        """Get recent pipeline logs"""
        try:
            # In production, fetch from actual log storage
            sample_logs = [
                {
                    "timestamp": "2025-01-02T10:30:00Z",
                    "level": "INFO",
                    "message": "Event Hub consumer started successfully"
                },
                {
                    "timestamp": "2025-01-02T10:30:05Z",
                    "level": "INFO",
                    "message": "Processed 10 events from partition 0"
                },
                {
                    "timestamp": "2025-01-02T10:30:10Z",
                    "level": "INFO",
                    "message": "Stored 5 alerts, 3 metrics, 2 logs"
                }
            ]
            
            return {
                "success": True,
                "logs": sample_logs[-limit:]
            }
        except Exception as e:
            logger.error(f"Failed to get pipeline logs: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to get pipeline logs: {str(e)}")

    async def trigger_ingestion(self, background_tasks) -> Dict[str, Any]:
        """Manually trigger data ingestion pipeline"""
        try:
            from datetime import datetime
            
            # In production, import and start actual ingestion service
            # For now, simulate the trigger
            background_tasks.add_task(self._run_ingestion_pipeline)
            
            return {
                "success": True,
                "message": "Data ingestion pipeline triggered",
                "data": {"status": "started", "triggered_at": datetime.utcnow().isoformat()}
            }
        except Exception as e:
            logger.error(f"Error triggering ingestion: {str(e)}")
            raise

    async def _run_ingestion_pipeline(self):
        """Background task to run ingestion pipeline"""
        try:
            logger.info("Running data ingestion pipeline in background")
            # In production, instantiate and run IngestionService
            pass
        except Exception as e:
            logger.error(f"Error in background ingestion: {str(e)}")

    async def start_background_services(self):
        """Start background services for data ingestion"""
        try:
            import asyncio
            import importlib.util
            from pathlib import Path
            
            data_ingestion_path = Path(__file__).parent.parent / "data_ingestion.py"
            spec = importlib.util.spec_from_file_location("data_ingestion", data_ingestion_path)
            if spec and spec.loader:
                data_ingestion_module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(data_ingestion_module)

                ingestion = data_ingestion_module.IngestionService()
                asyncio.create_task(ingestion.start_consumer())
                logger.info("Background data ingestion service started via pipeline handler")
            else:
                logger.warning("Could not load data ingestion module")
        except Exception as e:
            logger.error(f"Error starting background services: {str(e)}")
            raise

def get_pipeline_handler() -> PipelineHandler:
    return PipelineHandler()