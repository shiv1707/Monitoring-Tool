"""
Automation Handler
Handles API requests for automation script management
"""
import logging
from typing import Dict, Any, List
from fastapi import HTTPException
from datetime import datetime
import uuid

logger = logging.getLogger(__name__)

class AutomationHandler:
    def __init__(self):
        # In production, store in database
        self.scripts_store = {
            "script-001": {
                "id": "script-001",
                "name": "VM Health Check",
                "description": "Check VM status and restart if needed",
                "content": """# VM Health Check Script
$vmName = "vm-prod-web-01"
$resourceGroup = "rg-prod-web"

# Check VM status
$vm = Get-AzVM -ResourceGroupName $resourceGroup -Name $vmName -Status
$powerState = ($vm.Statuses | Where-Object {$_.Code -like "PowerState/*"}).DisplayStatus

Write-Output "VM $vmName status: $powerState"

if ($powerState -ne "VM running") {
    Write-Output "Starting VM..."
    Start-AzVM -ResourceGroupName $resourceGroup -Name $vmName
    Write-Output "VM started successfully"
} else {
    Write-Output "VM is already running"
}""",
                "tags": ["vm", "health", "restart"],
                "created_at": "2025-01-01T12:00:00Z",
                "lastModified": "2025-01-02T08:30:00Z"
            },
            "script-002": {
                "id": "script-002",
                "name": "Scale App Service",
                "description": "Scale App Service plan based on CPU usage",
                "content": """# App Service Scaling Script
$appServicePlan = "asp-prod-web"
$resourceGroup = "rg-prod-web"
$targetCpuThreshold = 70

# Get current metrics
$metrics = Get-AzMetric -ResourceId "/subscriptions/sub-id/resourceGroups/$resourceGroup/providers/Microsoft.Web/serverfarms/$appServicePlan" -MetricName "CpuPercentage" -TimeGrain 00:05:00

$avgCpu = ($metrics.Data | Measure-Object -Property Average -Average).Average

Write-Output "Current average CPU: $avgCpu%"

if ($avgCpu -gt $targetCpuThreshold) {
    Write-Output "CPU usage high, scaling up..."
    # Scale up logic here
    Set-AzAppServicePlan -ResourceGroupName $resourceGroup -Name $appServicePlan -Tier "Standard" -NumberofWorkers 3
    Write-Output "Scaled up successfully"
} else {
    Write-Output "CPU usage normal, no scaling needed"
}""",
                "tags": ["app-service", "scaling", "cpu"],
                "created_at": "2025-01-01T14:00:00Z",
                "lastModified": "2025-01-02T09:15:00Z"
            }
        }

    async def get_scripts(self) -> Dict[str, Any]:
        """Get all automation scripts"""
        try:
            scripts = list(self.scripts_store.values())
            return {
                "success": True,
                "scripts": scripts
            }
        except Exception as e:
            logger.error(f"Failed to get scripts: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to get scripts: {str(e)}")

    async def save_script(self, script_data: Dict[str, Any]) -> Dict[str, Any]:
        """Save a new or updated automation script"""
        try:
            # Validate required fields
            required_fields = ['name', 'content']
            for field in required_fields:
                if field not in script_data or not script_data[field]:
                    raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
            
            # Generate ID if new script
            script_id = script_data.get('id', f"script-{str(uuid.uuid4())[:8]}")
            
            # Create script object
            script = {
                "id": script_id,
                "name": script_data['name'],
                "description": script_data.get('description', ''),
                "content": script_data['content'],
                "tags": script_data.get('tags', []),
                "created_at": self.scripts_store.get(script_id, {}).get('created_at', datetime.utcnow().isoformat()),
                "lastModified": datetime.utcnow().isoformat()
            }
            
            # Store script
            self.scripts_store[script_id] = script
            
            logger.info(f"Script saved: {script_id}")
            return {
                "success": True,
                "message": "Script saved successfully",
                "script_id": script_id
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to save script: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to save script: {str(e)}")

    async def execute_script(self, execution_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an automation script"""
        try:
            script_id = execution_data.get('script_id')
            if not script_id:
                raise HTTPException(status_code=400, detail="Missing script_id")
            
            script = self.scripts_store.get(script_id)
            if not script:
                raise HTTPException(status_code=404, detail="Script not found")
            
            # In production, actually execute the script in Azure Automation Account
            # For now, simulate execution
            execution_result = {
                "execution_id": f"exec-{str(uuid.uuid4())[:8]}",
                "script_id": script_id,
                "script_name": script['name'],
                "status": "completed",
                "started_at": datetime.utcnow().isoformat(),
                "completed_at": datetime.utcnow().isoformat(),
                "output": f"Script '{script['name']}' executed successfully\nSample output: Operation completed without errors",
                "exit_code": 0
            }
            
            logger.info(f"Script executed: {script_id}")
            return {
                "success": True,
                "execution": execution_result
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to execute script: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to execute script: {str(e)}")

    async def delete_script(self, script_id: str) -> Dict[str, Any]:
        """Delete an automation script"""
        try:
            if script_id not in self.scripts_store:
                raise HTTPException(status_code=404, detail="Script not found")
            
            script_name = self.scripts_store[script_id]['name']
            del self.scripts_store[script_id]
            
            logger.info(f"Script deleted: {script_id}")
            return {
                "success": True,
                "message": f"Script '{script_name}' deleted successfully"
            }
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to delete script: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Failed to delete script: {str(e)}")

def get_automation_handler() -> AutomationHandler:
    return AutomationHandler()