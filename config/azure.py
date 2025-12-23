"""
Azure Identity and Client Configuration for AIOps Assistant
Singleton pattern for Azure credential management and client instantiation
"""
import os
import logging
from typing import Optional
from azure.identity import DefaultAzureCredential, ClientSecretCredential, ChainedTokenCredential
from azure.mgmt.resource import ResourceManagementClient
from azure.mgmt.resourcegraph import ResourceGraphClient

logger = logging.getLogger(__name__)

class AzureIdentityConfig:
    """
    Singleton class for Azure identity and credential management
    """
    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AzureIdentityConfig, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self._setup_credentials()
            self._initialized = True

    def _setup_credentials(self):
        """Setup Azure credentials with multiple authentication methods"""
        self.subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")
        self.tenant_id = os.getenv("AZURE_TENANT_ID")
        self.client_id = os.getenv("AZURE_CLIENT_ID")
        self.client_secret = os.getenv("AZURE_CLIENT_SECRET")

        if not self.subscription_id:
            raise ValueError("AZURE_SUBSCRIPTION_ID environment variable is required")

        # Create credential chain
        credentials = []

        if self.client_id and self.client_secret and self.tenant_id:
            credentials.append(
                ClientSecretCredential(
                    tenant_id=self.tenant_id,
                    client_id=self.client_id,
                    client_secret=self.client_secret
                )
            )

        credentials.append(DefaultAzureCredential())
        self.credential = ChainedTokenCredential(*credentials)

    @property
    def azure_credential(self):
        return self.credential

    @property
    def azure_subscription_id(self) -> str:
        if not self.subscription_id:
            raise ValueError("Azure subscription ID not configured")
        return self.subscription_id


class AzureClientManager:
    """
    Singleton class for Azure client management
    """
    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AzureClientManager, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self.identity_config = AzureIdentityConfig()
            self._clients = {}
            self._initialized = True

    def get_resource_management_client(self) -> ResourceManagementClient:
        if "resource_management" not in self._clients:
            self._clients["resource_management"] = ResourceManagementClient(
                credential=self.identity_config.azure_credential,
                subscription_id=self.identity_config.azure_subscription_id
            )
        return self._clients["resource_management"]

    def get_resource_graph_client(self) -> ResourceGraphClient:
        if "resource_graph" not in self._clients:
            self._clients["resource_graph"] = ResourceGraphClient(
                credential=self.identity_config.azure_credential
            )
        return self._clients["resource_graph"]

    def test_connectivity(self) -> bool:
        """Test Azure connectivity and authentication"""
        try:
            # Test with Resource Management client
            resource_client = self.get_resource_management_client()
            # Simple test - list resource groups
            resource_groups = list(resource_client.resource_groups.list())
            logger.info("Azure connectivity test successful")
            return True
        except Exception as e:
            logger.error(f"Azure connectivity test failed: {e}")
            return False


# Global singleton instances
def get_azure_identity() -> AzureIdentityConfig:
    return AzureIdentityConfig()

def get_azure_clients() -> AzureClientManager:
    return AzureClientManager()

azure_client = get_azure_clients()