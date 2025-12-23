"""
AIOps Assistant - Main FastAPI Application
Provides APIs for Azure monitoring, automation, and insights
"""
# Load environment variables first, before any other imports
from dotenv import load_dotenv
from pathlib import Path

# Load .env file from project root
env_path = Path(__file__).parent.parent / ".env"
load_dotenv(env_path)

from fastapi import FastAPI, Depends, HTTPException, status, BackgroundTasks
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import os
import logging
from datetime import datetime
import asyncio

# Configure logging with Azure Application Insights
import logging
import os
from opencensus.ext.azure.log_exporter import AzureLogHandler

# Setup console logging first
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]  # Ensure console output
)
logger = logging.getLogger(__name__)

# Add Application Insights handler if connection string is available
conn_str = os.getenv("APPINSIGHTS_CONNECTION_STRING")
if conn_str:
    # Add Azure handler without removing console handler
    azure_handler = AzureLogHandler(connection_string=conn_str)
    logger.addHandler(azure_handler)
    logger.info("Application Insights connected")
else:
    logger.info("Application Insights not configured - using console logging only")

# Import handlers
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# Import handlers
from handlers.azure_handler import get_azure_handler
from handlers.data_handler import get_data_handler
from handlers.health_handler import get_health_handler
from handlers.config_handler import get_config_handler
from handlers.pipeline_handler import get_pipeline_handler
from handlers.monitoring_handler import get_monitoring_handler
from handlers.sre_handler import get_sre_handler
from handlers.automation_handler import get_automation_handler
from handlers.devops_handler import DevOpsHandler

# Initialize handlers
azure_resource_handler = get_azure_handler()
data_mgmt_handler = get_data_handler()
health_mgmt_handler = get_health_handler()
config_handler = get_config_handler()
pipeline_handler = get_pipeline_handler()
monitoring_handler = get_monitoring_handler()
sre_handler = get_sre_handler()
automation_handler = get_automation_handler()
devops_handler = DevOpsHandler()

app = FastAPI(
    title="AIOps Assistant API",
    description="Azure AIOps platform for monitoring, analysis and automated operations",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
# security = HTTPBearer()

# Global Azure client manager instance
# azure_client is imported from config module above

# Pydantic models
class BaseResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Dict[str, Any]] = None
    timestamp: datetime = datetime.utcnow()

class AzureResourceInfo(BaseModel):
    id: str
    name: str
    type: str
    location: str
    resource_group: str
    subscription_id: str
    status: str
    tags: Dict[str, str] = {}

class HealthStatus(BaseModel):
    status: str
    total_resources: int
    healthy_resources: int
    unhealthy_resources: int
    critical_alerts: int

class SREOperation(BaseModel):
    operation_type: str
    resource_id: str
    parameters: Dict[str, Any] = {}
    auto_approve: bool = False

# Dependency for authentication (simplified for demo)
# async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
#     # In production, validate JWT token here
#     return {"user_id": "demo_user", "email": "user@company.com"}

@app.get("/", response_model=BaseResponse)
async def root():
    """Health check and API information"""
    logger.info("Root endpoint accessed")
    return BaseResponse(
        success=True,
        message="AIOps Assistant API is running",
        data={
            "version": "1.0.0",
            "features": [
                "Azure Resource Monitoring",
                "Log Ingestion Pipeline",
                "CMDB Synchronization",
                "RAG-based Assistant",
                "SRE Automation"
            ]
        }
    )

@app.get("/health")
async def health_check():
    """Simple health check for load balancers"""
    return {"status": "healthy", "timestamp": datetime.utcnow()}

@app.get("/api/v1/azure/overview", response_model=BaseResponse)
async def get_azure_overview():
    """Get overall Azure account health and summary"""
    try:
        logger.info("Getting Azure overview")

        # Get resource summary from Azure Resource Graph
        overview_data = await azure_resource_handler.get_account_overview()

        return BaseResponse(
            success=True,
            message="Azure overview retrieved successfully",
            data=overview_data
        )
    except Exception as e:
        logger.error(f"Error getting Azure overview: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get Azure overview: {str(e)}")

@app.get("/api/v1/azure/resources", response_model=List[AzureResourceInfo])
async def get_azure_resources(
    subscription_id: Optional[str] = None,
    resource_type: Optional[str] = None
):
    """Get Azure resources with optional filtering"""
    try:
        logger.info("Getting Azure resources")

        resources = await azure_resource_handler.get_resources(
            subscription_id=subscription_id,
            resource_type=resource_type
        )

        return resources
    except Exception as e:
        logger.error(f"Error getting Azure resources: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get Azure resources: {str(e)}")

@app.get("/api/v1/azure/health", response_model=HealthStatus)
async def get_azure_health():
    """Get Azure resource health status"""
    try:
        logger.info("Getting Azure health status")

        health_data = await azure_resource_handler.get_health_status()

        return HealthStatus(**health_data)
    except Exception as e:
        logger.error(f"Error getting Azure health: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get Azure health: {str(e)}")

@app.post("/api/v1/sre/execute", response_model=BaseResponse)
async def execute_sre_operation(
    operation: SREOperation,
    background_tasks: BackgroundTasks
):
    """Execute SRE automation operation"""
    try:
        logger.info(f"SRE operation requested: {operation.operation_type}")

        result = await sre_handler.execute_operation(operation, background_tasks, {"user_id": "demo_user", "email": "user@company.com"})
        return result

    except Exception as e:
        logger.error(f"Error executing SRE operation: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to execute SRE operation: {str(e)}")

@app.get("/api/v1/assistant/chat")
async def chat_with_assistant(query: str):
    """Chat with RAG-based AI assistant"""
    try:
        logger.info(f"Assistant query: {query[:100]}")

        result = await sre_handler.chat_with_assistant(query)
        return result
    except Exception as e:
        logger.error(f"Error in assistant chat: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Assistant error: {str(e)}")

@app.post("/api/v1/ingestion/trigger")
async def trigger_ingestion(background_tasks: BackgroundTasks):
    """Manually trigger data ingestion pipeline"""
    try:
        logger.info("Manual ingestion triggered")

        result = await pipeline_handler.trigger_ingestion(background_tasks)
        return result
    except Exception as e:
        logger.error(f"Error triggering ingestion: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to trigger ingestion: {str(e)}")

@app.post("/api/v1/cmdb/sync")
async def sync_cmdb(background_tasks: BackgroundTasks):
    """Manually trigger CMDB synchronization"""
    try:
        logger.info("Manual CMDB sync triggered")

        result = await config_handler.sync_cmdb(background_tasks)
        return result
    except Exception as e:
        logger.error(f"Error triggering CMDB sync: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to trigger CMDB sync: {str(e)}")

@app.post("/api/v1/data/init", response_model=BaseResponse)
async def initialize_data_services():
    """Initialize database and storage"""
    try:
        logger.info("Initializing data services")

        db_result = await data_mgmt_handler.initialize_database()
        storage_result = await data_mgmt_handler.initialize_storage()

        return BaseResponse(
            success=True,
            message="Data services initialized successfully",
            data={
                "database": db_result,
                "storage": storage_result
            }
        )
    except Exception as e:
        logger.error(f"Error initializing data services: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to initialize data services: {str(e)}")

@app.post("/api/v1/data/event", response_model=BaseResponse)
async def send_event(
    event_data: Dict[str, Any],
    event_type: str = "api_event"
):
    """Send event to EventHub"""
    try:
        logger.info("Sending event")

        result = await data_mgmt_handler.send_event(event_data, event_type)

        return BaseResponse(
            success=True,
            message="Event sent successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error sending event: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to send event: {str(e)}")

@app.post("/api/v1/data/upload", response_model=BaseResponse)
async def upload_data(
    data: Dict[str, Any],
    data_type: str = "general"
):
    """Upload data to blob storage"""
    try:
        logger.info("Uploading data")

        result = await data_mgmt_handler.upload_data(data, data_type)

        return BaseResponse(
            success=True,
            message="Data uploaded successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error uploading data: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to upload data: {str(e)}")

@app.get("/api/v1/system/health", response_model=BaseResponse)
async def get_system_health():
    """Get system health status"""
    try:
        logger.info("Getting system health status")

        health_data = await health_mgmt_handler.get_api_health()

        return BaseResponse(
            success=True,
            message="System health retrieved successfully",
            data=health_data
        )
    except Exception as e:
        logger.error(f"Error getting system health: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get system health: {str(e)}")

@app.get("/api/v1/system/info", response_model=BaseResponse)
async def get_system_info():
    """Get system information and metrics"""
    try:
        logger.info("Getting system information")

        info_data = await health_mgmt_handler.get_system_info()

        return BaseResponse(
            success=True,
            message="System information retrieved successfully",
            data=info_data
        )
    except Exception as e:
        logger.error(f"Error getting system info: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get system info: {str(e)}")

# Configuration endpoints
@app.post("/api/v1/config/azure", response_model=BaseResponse)
async def save_azure_config(config_data: Dict[str, Any]):
    """Save Azure configuration"""
    try:
        logger.info("Saving Azure config")
        result = await config_handler.save_azure_config(config_data)
        return BaseResponse(
            success=True,
            message="Configuration saved successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error saving Azure config: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to save configuration: {str(e)}")

@app.get("/api/v1/config/azure", response_model=BaseResponse)
async def get_azure_config():
    """Get Azure configuration"""
    try:
        logger.info("Getting Azure config")
        result = await config_handler.get_azure_config()
        return BaseResponse(
            success=True,
            message="Configuration retrieved successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error getting Azure config: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get configuration: {str(e)}")

# Pipeline endpoints
@app.get("/api/v1/pipeline/status", response_model=BaseResponse)
async def get_pipeline_status():
    """Get pipeline status"""
    try:
        logger.info("Getting pipeline status")
        result = await pipeline_handler.get_pipeline_status()
        return BaseResponse(
            success=True,
            message="Pipeline status retrieved successfully",
            data=result["status"]
        )
    except Exception as e:
        logger.error(f"Error getting pipeline status: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get pipeline status: {str(e)}")

@app.post("/api/v1/pipeline/start", response_model=BaseResponse)
async def start_pipeline():
    """Start pipeline"""
    try:
        logger.info("Starting pipeline")
        result = await pipeline_handler.start_pipeline()
        return BaseResponse(
            success=True,
            message="Pipeline started successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error starting pipeline: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to start pipeline: {str(e)}")

@app.post("/api/v1/pipeline/stop", response_model=BaseResponse)
async def stop_pipeline():
    """Stop pipeline"""
    try:
        logger.info("Stopping pipeline")
        result = await pipeline_handler.stop_pipeline()
        return BaseResponse(
            success=True,
            message="Pipeline stopped successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error stopping pipeline: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to stop pipeline: {str(e)}")

@app.get("/api/v1/pipeline/logs", response_model=BaseResponse)
async def get_pipeline_logs():
    """Get pipeline logs"""
    try:
        logger.info("Getting pipeline logs")
        result = await pipeline_handler.get_pipeline_logs()
        return BaseResponse(
            success=True,
            message="Pipeline logs retrieved successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error getting pipeline logs: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get pipeline logs: {str(e)}")

# Monitoring endpoints
@app.get("/api/v1/monitoring/{data_type}", response_model=BaseResponse)
async def get_monitoring_data(data_type: str):
    """Get monitoring data by type (alerts, scaling, cost)"""
    try:
        logger.info(f"Getting {data_type} monitoring data")

        if data_type == "alerts":
            result = await monitoring_handler.get_alerts_data()
        elif data_type == "scaling":
            result = await monitoring_handler.get_scaling_data()
        elif data_type == "cost":
            result = await monitoring_handler.get_cost_data()
        else:
            raise HTTPException(status_code=400, detail="Invalid data type. Use: alerts, scaling, or cost")

        return BaseResponse(
            success=True,
            message=f"{data_type.title()} data retrieved successfully",
            data=result["data"]
        )
    except Exception as e:
        logger.error(f"Error getting {data_type} monitoring data: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get {data_type} monitoring data: {str(e)}")

# SRE Assistant endpoints
@app.get("/api/v1/sre/alerts", response_model=BaseResponse)
async def get_sre_alerts():
    """Get Azure alerts for SRE analysis"""
    try:
        logger.info("Getting SRE alerts")
        result = await sre_handler.get_azure_alerts()
        return BaseResponse(
            success=True,
            message="Alerts retrieved successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error getting SRE alerts: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get SRE alerts: {str(e)}")

@app.post("/api/v1/sre/rca", response_model=BaseResponse)
async def generate_rca(alert_data: Dict[str, Any]):
    """Generate Root Cause Analysis for an alert"""
    try:
        logger.info("Generating RCA")
        result = await sre_handler.generate_rca(alert_data)
        return BaseResponse(
            success=True,
            message="RCA generated successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error generating RCA: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to generate RCA: {str(e)}")

# Automation endpoints
@app.get("/api/v1/automation/scripts", response_model=BaseResponse)
async def get_automation_scripts():
    """Get automation scripts"""
    try:
        logger.info("Getting automation scripts")
        result = await automation_handler.get_scripts()
        return BaseResponse(
            success=True,
            message="Scripts retrieved successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error getting automation scripts: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get automation scripts: {str(e)}")

@app.post("/api/v1/automation/scripts", response_model=BaseResponse)
async def save_automation_script(script_data: Dict[str, Any]):
    """Save automation script"""
    try:
        logger.info("Saving automation script")
        result = await automation_handler.save_script(script_data)
        return BaseResponse(
            success=True,
            message="Script saved successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error saving automation script: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to save automation script: {str(e)}")

@app.post("/api/v1/automation/execute", response_model=BaseResponse)
async def execute_automation_script(execution_data: Dict[str, Any]):
    """Execute automation script"""
    try:
        logger.info("Executing automation script")
        result = await automation_handler.execute_script(execution_data)
        return BaseResponse(
            success=True,
            message="Script executed successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error executing automation script: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to execute automation script: {str(e)}")

@app.delete("/api/v1/automation/scripts/{script_id}", response_model=BaseResponse)
async def delete_automation_script(script_id: str):
    """Delete automation script"""
    try:
        logger.info(f"Deleting automation script {script_id}")
        result = await automation_handler.delete_script(script_id)
        return BaseResponse(
            success=True,
            message="Script deleted successfully",
            data=result
        )
    except Exception as e:
        logger.error(f"Error deleting automation script: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to delete automation script: {str(e)}")

# DevOps Assistant endpoints
@app.get("/api/v1/devops/pipelines", response_model=BaseResponse)
async def get_pipelines(limit: int = 50):
    """Get recent pipeline runs"""
    try:
        logger.info(f"Getting recent pipelines (limit: {limit})")
        pipelines = await devops_handler.get_pipelines(limit)
        
        # Convert to dict for JSON serialization
        pipeline_data = [pipeline.dict() for pipeline in pipelines]
        
        return BaseResponse(
            success=True,
            message="Pipelines retrieved successfully",
            data=pipeline_data
        )
    except Exception as e:
        logger.error(f"Error getting pipelines: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get pipelines: {str(e)}")

@app.get("/api/v1/devops/pipelines/{pipeline_id}", response_model=BaseResponse)
async def get_pipeline_details(pipeline_id: str):
    """Get detailed information about a specific pipeline"""
    try:
        logger.info(f"Getting pipeline details for {pipeline_id}")
        pipeline = await devops_handler.get_pipeline_details(pipeline_id)
        
        if not pipeline:
            raise HTTPException(status_code=404, detail="Pipeline not found")
        
        return BaseResponse(
            success=True,
            message="Pipeline details retrieved successfully",
            data=pipeline.dict()
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting pipeline details: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get pipeline details: {str(e)}")

@app.get("/api/v1/devops/troubleshooting", response_model=BaseResponse)
async def get_troubleshooting_tips():
    """Get AI-generated troubleshooting tips"""
    try:
        logger.info("Getting troubleshooting tips")
        tips = await devops_handler.get_troubleshooting_tips()
        
        # Convert to dict for JSON serialization
        tips_data = [tip.dict() for tip in tips]
        
        return BaseResponse(
            success=True,
            message="Troubleshooting tips retrieved successfully",
            data=tips_data
        )
    except Exception as e:
        logger.error(f"Error getting troubleshooting tips: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get troubleshooting tips: {str(e)}")

@app.get("/api/v1/devops/metrics", response_model=BaseResponse)
async def get_devops_metrics():
    """Get DevOps performance metrics"""
    try:
        logger.info("Getting DevOps metrics")
        metrics = await devops_handler.get_devops_metrics()
        
        return BaseResponse(
            success=True,
            message="DevOps metrics retrieved successfully",
            data=metrics.dict()
        )
    except Exception as e:
        logger.error(f"Error getting DevOps metrics: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get DevOps metrics: {str(e)}")

@app.post("/api/v1/devops/pipelines/{pipeline_id}/retry", response_model=BaseResponse)
async def retry_pipeline(pipeline_id: str):
    """Retry a failed pipeline"""
    try:
        logger.info(f"Retrying pipeline {pipeline_id}")
        result = await devops_handler.retry_pipeline(pipeline_id)
        
        return BaseResponse(
            success=result["success"],
            message=result["message"],
            data=result
        )
    except Exception as e:
        logger.error(f"Error retrying pipeline: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to retry pipeline: {str(e)}")

@app.post("/api/v1/devops/pipelines/{pipeline_id}/analyze", response_model=BaseResponse)
async def analyze_pipeline_failure(pipeline_id: str, stage_name: str):
    """Analyze pipeline failure and provide recommendations"""
    try:
        logger.info(f"Analyzing failure for pipeline {pipeline_id}, stage {stage_name}")
        result = await devops_handler.analyze_failure(pipeline_id, stage_name)
        
        return BaseResponse(
            success=result["success"],
            message=result.get("message", "Analysis completed"),
            data=result.get("analysis", {})
        )
    except Exception as e:
        logger.error(f"Error analyzing pipeline failure: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to analyze pipeline failure: {str(e)}")

@app.get("/api/v1/devops/pipelines/{pipeline_id}/logs", response_model=BaseResponse)
async def get_pipeline_logs(pipeline_id: str, stage_name: Optional[str] = None):
    """Get detailed logs for a pipeline or specific stage"""
    try:
        logger.info(f"Getting logs for pipeline {pipeline_id}, stage {stage_name}")
        result = await devops_handler.get_pipeline_logs(pipeline_id, stage_name)
        
        return BaseResponse(
            success=result["success"],
            message=result.get("message", "Logs retrieved successfully"),
            data=result.get("logs", {})
        )
    except Exception as e:
        logger.error(f"Error getting pipeline logs: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to get pipeline logs: {str(e)}")

@app.post("/api/v1/devops/diagnostics", response_model=BaseResponse)
async def run_diagnostics(pipeline_id: Optional[str] = None):
    """Run diagnostics on pipeline infrastructure"""
    try:
        logger.info(f"Running diagnostics for pipeline {pipeline_id}")
        result = await devops_handler.run_diagnostics(pipeline_id)
        
        return BaseResponse(
            success=result["success"],
            message=result.get("message", "Diagnostics completed"),
            data=result.get("diagnostics", {})
        )
    except Exception as e:
        logger.error(f"Error running diagnostics: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Failed to run diagnostics: {str(e)}")

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("AIOps Assistant API starting up...")
    logger.info("Azure client manager initialized")

    # Start background services only if properly configured
    try:
        eventhub_conn = os.getenv("EVENTHUB_CONNECTION_STRING")
        storage_conn = os.getenv("AZURE_STORAGE_CONNECTION_STRING")

        # Check if configuration values exist
        if eventhub_conn and storage_conn:
            # Delegate to pipeline handler for startup
            await pipeline_handler.start_background_services()
            logger.info("Background data ingestion service started")
        else:
            logger.info("Event Hub or Storage not configured - skipping data ingestion service")
    except Exception as e:
        logger.warning(f"Failed to start background services: {str(e)}")

    logger.info("AIOps Assistant API startup complete")

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("AIOps Assistant API shutting down...")
    try:
        # TODO: Implement cleanup
        pass
        logger.info("Azure client cleanup completed")
    except Exception as e:
        logger.warning(f"Error during cleanup: {str(e)}")
    logger.info("AIOps Assistant API shutdown complete")

async def run_server():
    """Run the FastAPI server with configuration from environment"""
    import uvicorn

    # Get configuration from environment
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", 8000))
    log_level = os.getenv("API_LOG_LEVEL", "info")
    reload = os.getenv("API_RELOAD", "false").lower() == "true"

    logger.info(f"Starting AIOps Assistant API server on {host}:{port}")

    config = uvicorn.Config(
        app=app,
        host=host,
        port=port,
        log_level=log_level,
        reload=reload
    )

    server = uvicorn.Server(config)
    await server.serve()

if __name__ == "__main__":
    import asyncio
    asyncio.run(run_server())
