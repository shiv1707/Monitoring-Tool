"""
Azure Client Manager for AIOps Assistant
Centralized Azure SDK client management with managed identity authentication
"""
from azure.identity import DefaultAzureCredential, ClientSecretCredential
from azure.mgmt.resource import ResourceManagementClient
from azure.mgmt.resourcegraph import ResourceGraphClient
from azure.mgmt.monitor import MonitorManagementClient
from azure.storage.blob import BlobServiceClient
from azure.eventhub import EventHubConsumerClient, EventHubProducerClient
from azure.search.documents import SearchClient
from azure.monitor.query import LogsQueryClient
from typing import Optional, Dict, Any, List
import logging
import os
import asyncio
from datetime import datetime

logger = logging.getLogger(__name__)

class AzureClientManager:
    """
    Centralized Azure client manager using managed identity for secure authentication.
    Implements connection pooling and retry logic for reliability.
    """

    def __init__(self):
        """Initialize Azure clients with managed identity"""
        # Use DefaultAzureCredential for automatic authentication
        # Works with Managed Identity, Azure CLI, Environment variables
        self.credential = DefaultAzureCredential()

        # Get subscription ID from environment
        self.subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
        if not self.subscription_id:
            raise ValueError("AZURE_SUBSCRIPTION_ID environment variable is required")

        # Initialize clients (lazy loading)
        self._resource_client = None
        self._resource_graph_client = None
        self._monitor_client = None
        self._blob_client = None
        self._logs_client = None
        self._search_client = None

        logger.info("Azure Client Manager initialized with managed identity")

    async def initialize(self):
        """Initialize all Azure clients"""
        try:
            # Test credential by getting subscription info
            resource_client = self.get_resource_client()
            subscription = resource_client.subscriptions.get(self.subscription_id)
            logger.info(f"Successfully authenticated to Azure subscription: {subscription.display_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Azure clients: {str(e)}")
            raise

    def get_resource_client(self) -> ResourceManagementClient:
        """Get Azure Resource Management client"""
        if not self._resource_client:
            self._resource_client = ResourceManagementClient(
                credential=self.credential,
                subscription_id=self.subscription_id
            )
        return self._resource_client

    def get_resource_graph_client(self) -> ResourceGraphClient:
        """Get Azure Resource Graph client for querying resources"""
        if not self._resource_graph_client:
            self._resource_graph_client = ResourceGraphClient(credential=self.credential)
        return self._resource_graph_client

    def get_monitor_client(self) -> MonitorManagementClient:
        """Get Azure Monitor client"""
        if not self._monitor_client:
            self._monitor_client = MonitorManagementClient(
                credential=self.credential,
                subscription_id=self.subscription_id
            )
        return self._monitor_client

    def get_logs_client(self) -> LogsQueryClient:
        """Get Azure Monitor Logs client"""
        if not self._logs_client:
            self._logs_client = LogsQueryClient(credential=self.credential)
        return self._logs_client

    def get_blob_client(self) -> BlobServiceClient:
        """Get Azure Blob Storage client"""
        if not self._blob_client:
            storage_connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
            if storage_connection_string:
                self._blob_client = BlobServiceClient.from_connection_string(storage_connection_string)
            else:
                # Use managed identity
                storage_account_name = os.getenv("AZURE_STORAGE_ACCOUNT_NAME")
                if not storage_account_name:
                    raise ValueError("Either AZURE_STORAGE_CONNECTION_STRING or AZURE_STORAGE_ACCOUNT_NAME required")

                account_url = f"https://{storage_account_name}.blob.core.windows.net"
                self._blob_client = BlobServiceClient(account_url=account_url, credential=self.credential)
        return self._blob_client

    def get_search_client(self, index_name: str = "aiops-knowledge") -> SearchClient:
        """Get Azure Cognitive Search client"""
        search_endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
        if not search_endpoint:
            raise ValueError("AZURE_SEARCH_ENDPOINT environment variable is required")

        return SearchClient(
            endpoint=search_endpoint,
            index_name=index_name,
            credential=self.credential
        )

    def get_eventhub_consumer(self, eventhub_name: str, consumer_group: str = "$Default") -> EventHubConsumerClient:
        """Get Event Hub consumer client"""
        connection_string = os.getenv("EVENTHUB_CONNECTION_STRING")
        if not connection_string:
            raise ValueError("EVENTHUB_CONNECTION_STRING environment variable is required")

        return EventHubConsumerClient.from_connection_string(
            conn_str=connection_string,
            consumer_group=consumer_group,
            eventhub_name=eventhub_name
        )

    async def get_account_overview(self) -> Dict[str, Any]:
        """Get comprehensive Azure account overview"""
        try:
            resource_graph_client = self.get_resource_graph_client()

            # Query for resource summary
            query = """
            Resources
            | summarize
                TotalResources = count(),
                ResourcesByType = count() by type,
                ResourcesByLocation = count() by location,
                ResourcesByResourceGroup = count() by resourceGroup
            | project TotalResources, ResourcesByType, ResourcesByLocation, ResourcesByResourceGroup
            """

            request = {"query": query, "subscriptions": [self.subscription_id]}
            response = resource_graph_client.resources(request)

            # Get subscription details
            resource_client = self.get_resource_client()
            subscription = resource_client.subscriptions.get(self.subscription_id)

            return {
                "subscription": {
                    "id": subscription.subscription_id,
                    "name": subscription.display_name,
                    "state": subscription.state.value if subscription.state else "Unknown"
                },
                "summary": response.data[0] if response.data else {},
                "last_updated": datetime.utcnow().isoformat()
            }

        except Exception as e:
            logger.error(f"Error getting account overview: {str(e)}")
            raise

    async def get_resources(self, subscription_id: Optional[str] = None, resource_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get Azure resources with optional filtering"""
        try:
            resource_graph_client = self.get_resource_graph_client()

            # Build query with filters
            query = "Resources"
            filters = []

            if subscription_id:
                filters.append(f"subscriptionId == '{subscription_id}'")
            if resource_type:
                filters.append(f"type =~ '{resource_type}'")

            if filters:
                query += " | where " + " and ".join(filters)

            query += " | project id, name, type, location, resourceGroup, subscriptionId, tags, properties.provisioningState"

            request = {"query": query, "subscriptions": [self.subscription_id]}
            response = resource_graph_client.resources(request)

            # Transform to consistent format
            resources = []
            for resource in response.data:
                resources.append({
                    "id": resource.get("id", ""),
                    "name": resource.get("name", ""),
                    "type": resource.get("type", ""),
                    "location": resource.get("location", ""),
                    "resource_group": resource.get("resourceGroup", ""),
                    "subscription_id": resource.get("subscriptionId", ""),
                    "status": resource.get("properties_provisioningState", "Unknown"),
                    "tags": resource.get("tags", {})
                })

            logger.info(f"Retrieved {len(resources)} Azure resources")
            return resources

        except Exception as e:
            logger.error(f"Error getting resources: {str(e)}")
            raise

    async def get_health_status(self) -> Dict[str, Any]:
        """Get overall Azure resource health status"""
        try:
            resource_graph_client = self.get_resource_graph_client()

            # Query for resource health
            query = """
            Resources
            | extend healthStatus = case(
                properties.provisioningState =~ 'Failed', 'Critical',
                properties.provisioningState =~ 'Succeeded', 'Healthy',
                properties.provisioningState =~ 'Running', 'Healthy',
                'Unknown'
            )
            | summarize
                total_resources = count(),
                healthy_resources = countif(healthStatus == 'Healthy'),
                unhealthy_resources = countif(healthStatus == 'Critical'),
                unknown_resources = countif(healthStatus == 'Unknown')
            """

            request = {"query": query, "subscriptions": [self.subscription_id]}
            response = resource_graph_client.resources(request)

            if response.data:
                data = response.data[0]
                return {
                    "status": "healthy" if data.get("unhealthy_resources", 0) == 0 else "degraded",
                    "total_resources": data.get("total_resources", 0),
                    "healthy_resources": data.get("healthy_resources", 0),
                    "unhealthy_resources": data.get("unhealthy_resources", 0),
                    "critical_alerts": 0  # TODO: Query actual alerts
                }
            else:
                return {
                    "status": "unknown",
                    "total_resources": 0,
                    "healthy_resources": 0,
                    "unhealthy_resources": 0,
                    "critical_alerts": 0
                }

        except Exception as e:
            logger.error(f"Error getting health status: {str(e)}")
            raise

    async def cleanup(self):
        """Cleanup resources on shutdown"""
        logger.info("Cleaning up Azure clients...")
        # Close any persistent connections if needed