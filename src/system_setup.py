"""
System Setup for AIOps Assistant
Initializes PostgreSQL, Storage Account, and other Azure services
"""
import asyncio
import logging
from typing import Dict, Any
import sys
from pathlib import Path

# Add services directory to path
services_path = Path(__file__).parent / "services"
sys.path.insert(0, str(services_path))

from postgres_service import PostgreSQLService
from storage_service import StorageService
from eventhub_service import EventHubService

logger = logging.getLogger(__name__)

class SystemSetup:
    """
    Handles initialization of all system components
    """

    def __init__(self):
        self.postgres_service = PostgreSQLService()
        self.storage_service = StorageService()
        self.eventhub_service = EventHubService()

    async def initialize_database(self) -> Dict[str, Any]:
        """Initialize PostgreSQL database with required tables"""
        try:
            logger.info("Initializing PostgreSQL database...")

            # Create tables
            await self.postgres_service.create_tables()

            # Test connection
            test_result = await self.postgres_service.execute_query(
                "SELECT 1 as test_connection"
            )

            logger.info("Database initialization completed successfully")
            return {
                "status": "success",
                "message": "Database tables created and connection verified",
                "test_connection": test_result[0] if test_result else None
            }

        except Exception as e:
            logger.error(f"Database initialization failed: {str(e)}")
            return {
                "status": "error",
                "message": f"Database initialization failed: {str(e)}"
            }

    async def initialize_storage(self) -> Dict[str, Any]:
        """Initialize Azure Blob Storage containers"""
        try:
            logger.info("Initializing Azure Blob Storage...")

            # Create containers
            await self.storage_service.ensure_containers_exist()

            # Test storage connectivity
            test_data = {"test": "connectivity", "timestamp": str(asyncio.get_event_loop().time())}
            test_blob = await self.storage_service.upload_log(test_data, "system_setup_test.json")

            logger.info("Storage initialization completed successfully")
            return {
                "status": "success",
                "message": "Storage containers created and connectivity verified",
                "containers_ensured": True,
                "test_blob": test_blob
            }

        except Exception as e:
            logger.error(f"Storage initialization failed: {str(e)}")
            return {
                "status": "error",
                "message": f"Storage initialization failed: {str(e)}"
            }

    async def initialize_eventhub(self) -> Dict[str, Any]:
        """Initialize and test Event Hub connectivity"""
        try:
            logger.info("Testing Event Hub connectivity...")

            # Send test event
            test_event = {
                "source": "system_setup",
                "message": "Event Hub connectivity test",
                "timestamp": str(asyncio.get_event_loop().time())
            }

            await self.eventhub_service.send_event(test_event, "system_test")

            logger.info("Event Hub connectivity test completed successfully")
            return {
                "status": "success",
                "message": "Event Hub connectivity verified",
                "test_event_sent": True
            }

        except Exception as e:
            logger.error(f"Event Hub connectivity test failed: {str(e)}")
            return {
                "status": "error",
                "message": f"Event Hub connectivity test failed: {str(e)}"
            }

    async def run_full_setup(self) -> Dict[str, Any]:
        """Run complete system initialization"""
        logger.info("Starting full system setup...")

        results = {
            "database": await self.initialize_database(),
            "storage": await self.initialize_storage(),
            "eventhub": await self.initialize_eventhub()
        }

        # Determine overall status
        all_successful = all(result["status"] == "success" for result in results.values())

        overall_result = {
            "overall_status": "success" if all_successful else "partial_failure",
            "message": "System setup completed" if all_successful else "System setup completed with some failures",
            "components": results,
            "setup_timestamp": str(asyncio.get_event_loop().time())
        }

        if all_successful:
            logger.info("Full system setup completed successfully")
        else:
            logger.warning("System setup completed with some failures")

        return overall_result

    async def verify_system_health(self) -> Dict[str, Any]:
        """Verify all system components are healthy"""
        try:
            logger.info("Verifying system health...")

            # Test database
            db_health = await self.postgres_service.execute_query("SELECT 1 as healthy")

            # Test storage (try to list blobs in logs container)
            storage_health = await self.storage_service.list_blobs(
                self.storage_service.config.container_logs, prefix="system"
            )

            # Note: Event Hub doesn't have a simple health check, but we can assume it's healthy if no errors
            eventhub_health = {"status": "assumed_healthy"}

            return {
                "status": "healthy",
                "database": {"healthy": len(db_health) > 0, "connection_test": db_health},
                "storage": {"healthy": True, "test_blobs_found": len(storage_health)},
                "eventhub": eventhub_health,
                "check_timestamp": str(asyncio.get_event_loop().time())
            }

        except Exception as e:
            logger.error(f"System health check failed: {str(e)}")
            return {
                "status": "unhealthy",
                "error": str(e),
                "check_timestamp": str(asyncio.get_event_loop().time())
            }

async def setup_system():
    """Main function to set up the system"""
    setup = SystemSetup()
    return await setup.run_full_setup()

async def verify_system():
    """Main function to verify system health"""
    setup = SystemSetup()
    return await setup.verify_system_health()

if __name__ == "__main__":
    async def main():
        print("=== AIOps Assistant System Setup ===")

        # Run setup
        setup_result = await setup_system()
        print(f"Setup Result: {setup_result}")

        print("\n=== System Health Verification ===")

        # Verify health
        health_result = await verify_system()
        print(f"Health Check Result: {health_result}")

    asyncio.run(main())