"""
SRE (Site Reliability Engineering) Agent for AIOps Assistant
Performs automated Azure operations based on insights and recommendations
Integrates with Azure MCP server for secure, audited operations
"""
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
import json
import os
from azure.identity import DefaultAzureCredential
from azure.mgmt.resource import ResourceManagementClient
from azure.mgmt.monitor import MonitorManagementClient
from azure.mgmt.compute import ComputeManagementClient
from azure.mgmt.web import WebSiteManagementClient

logger = logging.getLogger(__name__)

class SREAgent:
    """
    SRE automation agent that performs Azure operations
    with proper validation, approval workflows, and audit logging
    """

    def __init__(self, azure_client_manager=None):
        """Initialize SRE agent with Azure clients"""
        self.credential = DefaultAzureCredential()
        self.subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")

        # Azure management clients
        self.resource_client = ResourceManagementClient(
            credential=self.credential,
            subscription_id=self.subscription_id
        )
        self.compute_client = ComputeManagementClient(
            credential=self.credential,
            subscription_id=self.subscription_id
        )
        self.web_client = WebSiteManagementClient(
            credential=self.credential,
            subscription_id=self.subscription_id
        )
        self.monitor_client = MonitorManagementClient(
            credential=self.credential,
            subscription_id=self.subscription_id
        )

        # Operation history and audit
        self.operation_history = []
        self.pending_operations = []

        # Azure client manager reference
        self.azure_client_manager = azure_client_manager

        logger.info("SRE Agent initialized with Azure management clients")

    async def validate_operation(self, operation: Dict[str, Any]) -> Dict[str, Any]:
        """Validate operation before execution"""
        try:
            operation_type = operation.get("operation_type")
            resource_id = operation.get("resource_id")
            parameters = operation.get("parameters", {})

            # Basic validation
            if not operation_type or not resource_id:
                return {
                    "valid": False,
                    "reason": "Missing operation_type or resource_id"
                }

            # Parse resource ID to get components
            resource_parts = self.parse_resource_id(resource_id)
            if not resource_parts:
                return {
                    "valid": False,
                    "reason": "Invalid resource ID format"
                }

            # Validate resource exists
            try:
                resource = self.resource_client.resources.get_by_id(
                    resource_id=resource_id,
                    api_version="2021-04-01"
                )
            except Exception as e:
                return {
                    "valid": False,
                    "reason": f"Resource not found: {str(e)}"
                }

            # Operation-specific validation
            validation_result = await self.validate_specific_operation(
                operation_type, resource, parameters
            )

            return validation_result

        except Exception as e:
            logger.error(f"Error validating operation: {str(e)}")
            return {
                "valid": False,
                "reason": f"Validation error: {str(e)}"
            }

    async def validate_specific_operation(
        self,
        operation_type: str,
        resource: Dict[str, Any],
        parameters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validate specific operation types"""

        # Define safe operations that can be auto-approved
        safe_operations = [
            "get_status",
            "get_metrics",
            "get_logs",
            "list_resources"
        ]

        # Define high-risk operations that need approval
        high_risk_operations = [
            "delete_resource",
            "stop_service",
            "modify_security_settings"
        ]

        if operation_type in safe_operations:
            return {
                "valid": True,
                "risk_level": "low",
                "auto_approve": True,
                "reason": "Safe read-only operation"
            }

        if operation_type in high_risk_operations:
            return {
                "valid": True,
                "risk_level": "high",
                "auto_approve": False,
                "reason": "High-risk operation requires approval"
            }

        # Specific validation by operation type
        if operation_type == "restart_vm":
            if resource.type != "Microsoft.Compute/virtualMachines":
                return {
                    "valid": False,
                    "reason": "Resource is not a virtual machine"
                }
            return {
                "valid": True,
                "risk_level": "medium",
                "auto_approve": False,
                "reason": "VM restart requires approval"
            }

        elif operation_type == "scale_webapp":
            if resource.type != "Microsoft.Web/sites":
                return {
                    "valid": False,
                    "reason": "Resource is not a web app"
                }

            scale_count = parameters.get("instance_count", 1)
            if scale_count > 10:
                return {
                    "valid": False,
                    "reason": "Scale count exceeds maximum allowed (10)"
                }

            return {
                "valid": True,
                "risk_level": "medium",
                "auto_approve": scale_count <= 3,
                "reason": f"Scale to {scale_count} instances"
            }

        elif operation_type == "update_app_settings":
            if resource.type != "Microsoft.Web/sites":
                return {
                    "valid": False,
                    "reason": "Resource is not a web app"
                }

            # Check for sensitive settings
            sensitive_keys = ["connectionstring", "password", "secret", "key"]
            settings = parameters.get("settings", {})

            for key in settings.keys():
                if any(sensitive in key.lower() for sensitive in sensitive_keys):
                    return {
                        "valid": True,
                        "risk_level": "high",
                        "auto_approve": False,
                        "reason": "Contains sensitive configuration"
                    }

            return {
                "valid": True,
                "risk_level": "low",
                "auto_approve": True,
                "reason": "Safe configuration update"
            }

        # Default for unknown operations
        return {
            "valid": True,
            "risk_level": "medium",
            "auto_approve": False,
            "reason": "Unknown operation type requires approval"
        }

    async def execute_operation(self, operation: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a validated operation"""
        operation_id = f"sre_{datetime.utcnow().timestamp()}"
        start_time = datetime.utcnow()

        try:
            logger.info(f"Executing SRE operation {operation_id}: {operation['operation_type']}")

            # Validate operation first
            validation = await self.validate_operation(operation)
            if not validation["valid"]:
                return {
                    "operation_id": operation_id,
                    "success": False,
                    "error": validation["reason"],
                    "executed_at": start_time.isoformat()
                }

            # Check if auto-approval is allowed
            if not validation.get("auto_approve", False):
                return await self.queue_operation(operation, {"user": "system"})

            # Execute the operation
            result = await self.perform_operation(operation)

            # Record in operation history
            operation_record = {
                "operation_id": operation_id,
                "operation_type": operation["operation_type"],
                "resource_id": operation["resource_id"],
                "parameters": operation["parameters"],
                "result": result,
                "executed_at": start_time.isoformat(),
                "completed_at": datetime.utcnow().isoformat(),
                "success": result.get("success", False),
                "validation": validation
            }

            self.operation_history.append(operation_record)

            logger.info(f"SRE operation {operation_id} completed successfully")
            return {
                "operation_id": operation_id,
                "success": True,
                "result": result,
                "executed_at": start_time.isoformat()
            }

        except Exception as e:
            logger.error(f"Error executing SRE operation {operation_id}: {str(e)}")
            return {
                "operation_id": operation_id,
                "success": False,
                "error": str(e),
                "executed_at": start_time.isoformat()
            }

    async def perform_operation(self, operation: Dict[str, Any]) -> Dict[str, Any]:
        """Perform the actual Azure operation"""
        operation_type = operation["operation_type"]
        resource_id = operation["resource_id"]
        parameters = operation.get("parameters", {})

        resource_parts = self.parse_resource_id(resource_id)

        try:
            if operation_type == "restart_vm":
                return await self.restart_virtual_machine(resource_parts)

            elif operation_type == "scale_webapp":
                return await self.scale_web_app(resource_parts, parameters)

            elif operation_type == "update_app_settings":
                return await self.update_app_settings(resource_parts, parameters)

            elif operation_type == "get_status":
                return await self.get_resource_status(resource_parts)

            elif operation_type == "get_metrics":
                return await self.get_resource_metrics(resource_parts, parameters)

            else:
                return {
                    "success": False,
                    "error": f"Unknown operation type: {operation_type}"
                }

        except Exception as e:
            logger.error(f"Error performing operation {operation_type}: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }

    async def restart_virtual_machine(self, resource_parts: Dict[str, str]) -> Dict[str, Any]:
        """Restart a virtual machine"""
        try:
            vm_name = resource_parts["resource_name"]
            resource_group = resource_parts["resource_group"]

            # Restart VM
            restart_operation = self.compute_client.virtual_machines.begin_restart(
                resource_group_name=resource_group,
                vm_name=vm_name
            )

            # Wait for completion (with timeout)
            await asyncio.to_thread(restart_operation.wait, timeout=300)

            return {
                "success": True,
                "message": f"Virtual machine {vm_name} restarted successfully",
                "vm_name": vm_name,
                "resource_group": resource_group
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to restart VM: {str(e)}"
            }

    async def scale_web_app(self, resource_parts: Dict[str, str], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Scale a web application"""
        try:
            site_name = resource_parts["resource_name"]
            resource_group = resource_parts["resource_group"]
            instance_count = parameters.get("instance_count", 1)

            # Get current app service plan
            site = self.web_client.web_apps.get(resource_group, site_name)
            plan_name = site.server_farm_id.split("/")[-1]

            # Update app service plan
            plan_update = {
                "sku": {
                    "name": "S1",  # Basic SKU for scaling
                    "capacity": instance_count
                }
            }

            self.web_client.app_service_plans.update(
                resource_group_name=resource_group,
                name=plan_name,
                app_service_plan=plan_update
            )

            return {
                "success": True,
                "message": f"Web app {site_name} scaled to {instance_count} instances",
                "site_name": site_name,
                "instance_count": instance_count
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to scale web app: {str(e)}"
            }

    async def update_app_settings(self, resource_parts: Dict[str, str], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Update web app application settings"""
        try:
            site_name = resource_parts["resource_name"]
            resource_group = resource_parts["resource_group"]
            new_settings = parameters.get("settings", {})

            # Get current settings
            current_settings = self.web_client.web_apps.list_application_settings(
                resource_group_name=resource_group,
                name=site_name
            )

            # Merge settings
            updated_settings = current_settings.properties.copy()
            updated_settings.update(new_settings)

            # Update settings
            self.web_client.web_apps.update_application_settings(
                resource_group_name=resource_group,
                name=site_name,
                app_settings={"properties": updated_settings}
            )

            return {
                "success": True,
                "message": f"Updated {len(new_settings)} app settings for {site_name}",
                "updated_settings": list(new_settings.keys())
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to update app settings: {str(e)}"
            }

    async def get_resource_status(self, resource_parts: Dict[str, str]) -> Dict[str, Any]:
        """Get resource status and health"""
        try:
            resource_id = self.build_resource_id(resource_parts)

            # Get resource details
            resource = self.resource_client.resources.get_by_id(
                resource_id=resource_id,
                api_version="2021-04-01"
            )

            return {
                "success": True,
                "resource_id": resource_id,
                "name": resource.name,
                "type": resource.type,
                "location": resource.location,
                "provisioning_state": resource.properties.get("provisioningState", "Unknown"),
                "tags": resource.tags or {}
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to get resource status: {str(e)}"
            }

    async def get_resource_metrics(self, resource_parts: Dict[str, str], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Get resource metrics"""
        try:
            resource_id = self.build_resource_id(resource_parts)
            metric_names = parameters.get("metrics", ["Percentage CPU"])
            timespan = parameters.get("timespan", "PT1H")  # Last hour

            # This is a simplified implementation
            # In practice, you'd use Azure Monitor Query client
            return {
                "success": True,
                "resource_id": resource_id,
                "metrics": metric_names,
                "timespan": timespan,
                "message": "Metrics retrieval would be implemented with Azure Monitor Query client"
            }

        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to get resource metrics: {str(e)}"
            }

    async def queue_operation(self, operation: Dict[str, Any], user: Dict[str, str]) -> Dict[str, Any]:
        """Queue operation for approval"""
        operation_id = f"pending_{datetime.utcnow().timestamp()}"

        pending_operation = {
            "operation_id": operation_id,
            "operation": operation,
            "requested_by": user,
            "requested_at": datetime.utcnow().isoformat(),
            "status": "pending_approval"
        }

        self.pending_operations.append(pending_operation)

        logger.info(f"Operation {operation_id} queued for approval")

        return {
            "operation_id": operation_id,
            "success": True,
            "message": "Operation queued for approval",
            "status": "pending_approval"
        }

    def parse_resource_id(self, resource_id: str) -> Optional[Dict[str, str]]:
        """Parse Azure resource ID into components"""
        try:
            parts = resource_id.strip("/").split("/")
            if len(parts) < 8:
                return None

            return {
                "subscription_id": parts[1],
                "resource_group": parts[3],
                "provider": parts[5],
                "resource_type": parts[6],
                "resource_name": parts[7]
            }
        except Exception:
            return None

    def build_resource_id(self, resource_parts: Dict[str, str]) -> str:
        """Build Azure resource ID from components"""
        return (
            f"/subscriptions/{resource_parts['subscription_id']}"
            f"/resourceGroups/{resource_parts['resource_group']}"
            f"/providers/{resource_parts['provider']}"
            f"/{resource_parts['resource_type']}"
            f"/{resource_parts['resource_name']}"
        )

    def get_operation_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent operation history"""
        return self.operation_history[-limit:]

    def get_pending_operations(self) -> List[Dict[str, Any]]:
        """Get operations pending approval"""
        return [op for op in self.pending_operations if op["status"] == "pending_approval"]

    def get_agent_status(self) -> Dict[str, Any]:
        """Get SRE agent status and statistics"""
        return {
            "is_initialized": True,
            "total_operations": len(self.operation_history),
            "pending_operations": len(self.get_pending_operations()),
            "success_rate": self.calculate_success_rate(),
            "last_operation": self.operation_history[-1] if self.operation_history else None
        }

    def calculate_success_rate(self) -> float:
        """Calculate operation success rate"""
        if not self.operation_history:
            return 0.0

        successful = sum(1 for op in self.operation_history if op.get("success", False))
        return (successful / len(self.operation_history)) * 100

async def test_sre_agent():
    """Test SRE agent functionality"""
    logger.info("Testing SRE agent from environment configuration")
    
    try:
        agent = SREAgent()
        status = agent.get_agent_status()
        logger.info(f"SRE Agent status: {status}")
        
        # Test with a safe operation
        test_operation = {
            "operation_type": "get_status",
            "resource_id": "/subscriptions/test/resourceGroups/test/providers/Microsoft.Web/sites/test",
            "parameters": {}
        }
        
        # Note: This will fail validation since it's a test resource, but it tests the validation logic
        validation = await agent.validate_operation(test_operation)
        logger.info(f"Validation test result: {validation}")
        
        return status
    except Exception as e:
        logger.error(f"SRE agent test failed: {str(e)}")
        raise

# For testing purposes
if __name__ == "__main__":
    async def main():
        await test_sre_agent()

    asyncio.run(main())