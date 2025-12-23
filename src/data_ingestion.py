"""
Data Ingestion Service for AIOps Assistant
Consumes events from Azure Event Hub and stores in Azure Blob Storage
Handles logs, alerts, metrics, and operations data
"""
import asyncio
import json
import logging
from datetime import datetime
from typing import Dict, Any, List
import os
import sys
from pathlib import Path

# Add services directory to path
services_path = Path(__file__).parent / "services"
sys.path.insert(0, str(services_path))

from azure.eventhub import EventData
from eventhub_service import EventHubService
from storage_service import StorageService

logger = logging.getLogger(__name__)

class IngestionService:
    """
    Event Hub ingestion service that processes Azure monitoring data
    and stores it in appropriate blob containers for analysis
    """

    def __init__(self):
        """Initialize ingestion service with service dependencies"""
        # Initialize service dependencies
        self.eventhub_service = EventHubService()
        self.storage_service = StorageService()

        # Event Hub configuration
        self.eventhub_name = os.getenv("EVENTHUB_NAME", "aiops-events")
        self.consumer_group = os.getenv("EVENTHUB_CONSUMER_GROUP", "$Default")

        # Get Event Hub consumer client from service
        self.consumer_client = None

        # Processing statistics
        self.processed_count = 0
        self.error_count = 0
        self.is_running = False

        logger.info("Data Ingestion Service initialized")

    async def initialize_storage_containers(self):
        """Initialize blob containers using storage service"""
        try:
            logger.info("Initializing storage containers...")
            await self.storage_service.ensure_containers_exist()
            logger.info("Storage containers initialized successfully")
            return {"status": "success", "message": "Containers initialized"}
        except Exception as e:
            logger.error(f"Error initializing storage containers: {str(e)}")
            raise

    async def process_event_batch(self, events: List[EventData]):
        """Process a batch of events from Event Hub"""
        try:
            for event in events:
                await self.process_single_event(event)
                self.processed_count += 1

        except Exception as e:
            logger.error(f"Error processing event batch: {str(e)}")
            self.error_count += 1

    async def process_single_event(self, event: EventData):
        """Process a single event and store in appropriate container"""
        try:
            # Parse event data
            event_body = event.body_as_str()
            event_data = json.loads(event_body)

            # Determine event type
            event_type = self.determine_event_type(event_data)

            # Generate filename with timestamp and unique ID
            timestamp = datetime.utcnow()
            filename = f"{timestamp.strftime('%Y%m%d_%H%M%S')}_{event_type}_{id(event)}.json"

            # Enrich event data with metadata
            enriched_data = {
                "ingestion_timestamp": timestamp.isoformat(),
                "event_type": event_type,
                "sequence_number": event.sequence_number,
                "partition_key": event.partition_key,
                "original_data": event_data
            }

            # Store in appropriate container using storage service
            await self.store_event_by_type(event_type, enriched_data, filename)

            logger.debug(f"Processed {event_type} event: {filename}")

        except Exception as e:
            logger.error(f"Error processing single event: {str(e)}")
            raise

    def determine_event_type(self, event_data: Dict[str, Any]) -> str:
        """Determine the type of event based on its structure"""
        # Check for Azure Monitor alert schema
        if "alertRule" in event_data or "alertContext" in event_data:
            return "alert"

        # Check for Azure Monitor metrics
        if "metricName" in event_data or "metrics" in event_data:
            return "metric"

        # Check for Azure Activity Log
        if "operationName" in event_data and "resourceId" in event_data:
            return "operation"

        # Default to log
        return "log"

    async def store_event_by_type(self, event_type: str, data: Dict[str, Any], filename: str):
        """Store event data using the appropriate storage service method"""
        try:
            if event_type == "alert":
                return await self.storage_service.upload_alert(data, filename)
            elif event_type == "metric":
                return await self.storage_service.upload_metric(data, filename)
            elif event_type == "operation":
                return await self.storage_service.upload_operation(data, filename)
            else:  # default to log
                return await self.storage_service.upload_log(data, filename)

        except Exception as e:
            logger.error(f"Error storing {event_type} event {filename}: {str(e)}")
            raise

    def on_event_batch(self, partition_context, events):
        """Event handler for Event Hub consumer (synchronous wrapper)"""
        try:
            # Get the current event loop and schedule the async task
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # Create a task in the current loop
                task = loop.create_task(self._async_on_event_batch(partition_context, events))
                # Since we can't await in sync context, we'll handle it differently
                # For now, we'll use a simpler sync approach
                self._sync_process_events(events)
            else:
                # If no loop is running, use asyncio.run
                asyncio.run(self._async_on_event_batch(partition_context, events))
        except Exception as e:
            logger.error(f"Error in event batch handler wrapper: {str(e)}")

    def _sync_process_events(self, events):
        """Synchronous event processing fallback"""
        try:
            if events:
                for event in events:
                    # Simple sync processing without storage operations
                    event_data = json.loads(event.body_as_str(encoding='UTF-8'))
                    event_type = self.determine_event_type(event_data)
                    logger.info(f"Received {event_type} event (sync processing)")
                    self.processed_count += 1
                    
                logger.info(f"Processed {len(events)} events synchronously")
        except Exception as e:
            logger.error(f"Error in sync event processing: {str(e)}")
            self.error_count += 1

    async def _async_on_event_batch(self, partition_context, events):
        """Async implementation of event batch handler"""
        try:
            if events:
                await self.process_event_batch(events)

                # Update checkpoint after successful processing
                await partition_context.update_checkpoint()

                logger.info(f"Processed {len(events)} events from partition {partition_context.partition_id}")

        except Exception as e:
            logger.error(f"Error in async event batch handler: {str(e)}")
            # Don't update checkpoint on error to allow retry

    def on_error(self, partition_context, error):
        """Error handler for Event Hub consumer (synchronous)"""
        logger.error(f"Error in partition {partition_context.partition_id}: {str(error)}")
        self.error_count += 1

    async def start_consumer(self):
        """Start the Event Hub consumer"""
        try:
            self.is_running = True

            # Initialize storage containers
            await self.initialize_storage_containers()

            # Create Event Hub consumer using EventHub service
            self.consumer_client = self.eventhub_service.config.get_consumer_client(
                consumer_group=self.consumer_group
            )

            logger.info(f"Starting Event Hub consumer for {self.eventhub_name}")

            # Start receiving events without async context manager
            await self.consumer_client.receive_batch(
                on_event_batch=self.on_event_batch,
                on_error=self.on_error,
                max_batch_size=100,
                max_wait_time=30
            )

        except Exception as e:
            logger.error(f"Error starting Event Hub consumer: {str(e)}")
            self.is_running = False
            # Cleanup consumer client if it was created
            if self.consumer_client:
                try:
                    await self.consumer_client.close()
                except Exception as cleanup_error:
                    logger.warning(f"Error during cleanup: {str(cleanup_error)}")
            raise

    async def stop_consumer(self):
        """Stop the Event Hub consumer"""
        try:
            self.is_running = False
            if self.consumer_client:
                await self.consumer_client.close()
            logger.info("Event Hub consumer stopped")
        except Exception as e:
            logger.error(f"Error stopping consumer: {str(e)}")

    async def run_pipeline(self):
        """Run the complete ingestion pipeline"""
        try:
            logger.info("Starting data ingestion pipeline...")

            # Initialize and start consumer
            await self.start_consumer()

        except Exception as e:
            logger.error(f"Error running ingestion pipeline: {str(e)}")
            raise

    def get_statistics(self) -> Dict[str, Any]:
        """Get ingestion statistics"""
        return {
            "processed_count": self.processed_count,
            "error_count": self.error_count,
            "is_running": self.is_running,
            "last_updated": datetime.utcnow().isoformat()
        }

async def run_ingestion_pipeline():
    """Run the data ingestion pipeline with environment configuration"""
    logger.info("Starting data ingestion pipeline from environment configuration")

    try:
        ingestion = IngestionService()
        await ingestion.run_pipeline()
    except Exception as e:
        logger.error(f"Failed to run ingestion pipeline: {str(e)}")
        raise

# For testing purposes
if __name__ == "__main__":
    async def main():
        await run_ingestion_pipeline()

    asyncio.run(main())