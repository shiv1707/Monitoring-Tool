"""
Main entry point for AIOps Assistant
Provides multiple startup modes and validation
"""
import asyncio
import logging
import sys
import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def validate_environment():
    """Validate that all required environment variables are set"""
    # Core required vars for basic functionality with DefaultAzureCredential
    required_vars = [
        "AZURE_SUBSCRIPTION_ID"  # Only subscription ID required for DefaultAzureCredential
    ]

    # Optional vars that enable specific features
    optional_vars = {
        "AZURE_TENANT_ID": "Explicit tenant (DefaultAzureCredential auto-detects if not provided)",
        "APPINSIGHTS_CONNECTION_STRING": "Application monitoring (for the app itself)",
        "POSTGRES_HOST": "CMDB functionality",
        "POSTGRES_USERNAME": "CMDB functionality",
        "POSTGRES_PASSWORD": "CMDB functionality",
        "EVENTHUB_CONNECTION_STRING": "Real-time data ingestion",
        "AZURE_STORAGE_CONNECTION_STRING": "Log storage",
        "AZURE_OPENAI_ENDPOINT": "AI assistant",
        "AZURE_SEARCH_ENDPOINT": "RAG search functionality"
    }

    missing_required = []
    for var in required_vars:
        if not os.getenv(var):
            missing_required.append(var)

    if missing_required:
        logger.error(f"Missing REQUIRED environment variables: {', '.join(missing_required)}")
        logger.error("Azure subscription ID is required for DefaultAzureCredential authentication")
        return False

    # Check optional vars and warn about missing features
    missing_optional = []
    for var, feature in optional_vars.items():
        if not os.getenv(var):
            missing_optional.append(f"{var} ({feature})")

    if missing_optional:
        logger.warning("Missing OPTIONAL environment variables - some features will be disabled:")
        for missing in missing_optional:
            logger.warning(f"  - {missing}")

    logger.info("Environment validation passed - using DefaultAzureCredential for Azure authentication")
    return True

async def test_azure_connectivity():
    """Test connectivity to Azure services"""
    try:
        # Import Azure configuration module directly without path manipulation
        import importlib.util

        # Load the Azure config module with a safe name
        config_path = os.path.join(os.path.dirname(__file__), 'config', 'azure.py')
        spec = importlib.util.spec_from_file_location("aiops_azure_config", config_path)
        if spec and spec.loader:
            azure_config_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(azure_config_module)

            azure_client = azure_config_module.get_azure_clients()

            # Test basic connectivity
            results = await azure_client.test_connectivity()

            # Check if at least resource graph works (which is what we actually use)
            if results.get("resource_graph", {}).get("status") == "success":
                resources_found = results["resource_graph"]["resources_found"]
                logger.info(f"Successfully connected to Azure Resource Graph - found {resources_found} resources")
                return True
            else:
                logger.error("Failed to connect to Azure Resource Graph")
                return False
        else:
            raise ImportError("Could not load Azure configuration module")

    except Exception as e:
        logger.error(f"Failed to connect to Azure: {str(e)}")
        return False

async def start_api_server():
    """Start the FastAPI server"""
    try:
        import importlib.util

        # Import API server from src directory
        api_path = os.path.join(os.path.dirname(__file__), 'src', 'api_server.py')
        spec = importlib.util.spec_from_file_location("api_server", api_path)
        if spec and spec.loader:
            api_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(api_module)

            # Call the run_server function which uses environment configuration
            await api_module.run_server()
        else:
            raise ImportError("Could not load API server module")

    except Exception as e:
        logger.error(f"Failed to start API server: {str(e)}")
        sys.exit(1)

async def start_ingestion_service():
    """Start the data ingestion service"""
    try:
        import importlib.util

        # Import from src directory
        src_path = os.path.join(os.path.dirname(__file__), 'src', 'data_ingestion.py')
        spec = importlib.util.spec_from_file_location("data_ingestion", src_path)
        if spec and spec.loader:
            data_ingestion_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(data_ingestion_module)

            # Call the run_ingestion_pipeline function
            await data_ingestion_module.run_ingestion_pipeline()
        else:
            raise ImportError("Could not load data ingestion module")

    except Exception as e:
        logger.error(f"Failed to start ingestion service: {str(e)}")
        sys.exit(1)

async def run_cmdb_sync():
    """Run CMDB synchronization"""
    try:
        import importlib.util

        # Import from src directory
        src_path = os.path.join(os.path.dirname(__file__), 'src', 'cmdb_cron.py')
        spec = importlib.util.spec_from_file_location("cmdb_cron", src_path)
        if spec and spec.loader:
            cmdb_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cmdb_module)

            # Call the run_cmdb_sync function
            await cmdb_module.run_cmdb_sync()
        else:
            raise ImportError("Could not load CMDB module")

    except Exception as e:
        logger.error(f"CMDB synchronization failed: {str(e)}")
        sys.exit(1)

async def test_components():
    """Test all components"""
    try:
        import importlib.util

        # Import the test components module
        test_path = os.path.join(os.path.dirname(__file__), 'src', 'test_components.py')
        spec = importlib.util.spec_from_file_location("test_components", test_path)
        if spec and spec.loader:
            test_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(test_module)

            # Call the test_all_components function
            return await test_module.test_all_components()
        else:
            raise ImportError("Could not load test components module")

    except Exception as e:
        logger.error(f"Component testing failed: {str(e)}")
        return False

async def main():
    """Main entry point with mode selection"""
    if len(sys.argv) < 2:
        print("Usage: python main.py <mode>")
        print("Modes:")
        print("  validate    - Validate environment and connectivity")
        print("  api         - Start API server")
        print("  ingestion   - Start data ingestion service")
        print("  cmdb        - Run CMDB synchronization")
        print("  test        - Test all components")
        print("  all         - Start API server with background services")
        sys.exit(1)

    mode = sys.argv[1].lower()

    # Always validate environment first
    if not await validate_environment():
        sys.exit(1)

    if mode == "validate":
        if await test_azure_connectivity():
            logger.info("Validation completed successfully")
        else:
            sys.exit(1)

    elif mode == "api":
        await start_api_server()

    elif mode == "ingestion":
        await start_ingestion_service()

    elif mode == "cmdb":
        await run_cmdb_sync()

    elif mode == "test":
        if await test_components():
            logger.info("All tests passed")
        else:
            sys.exit(1)

    elif mode == "all":
        # Start API server (background services start automatically)
        await start_api_server()

    else:
        logger.error(f"Unknown mode: {mode}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())