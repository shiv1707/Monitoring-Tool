"""
Event Hub Service for AIOps Assistant
Handles event streaming and real-time data ingestion
"""
import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
import asyncio
import sys
from pathlib import Path

# Add parent directory to path for config imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from config.eventhub import get_eventhub_config

logger = logging.getLogger(__name__)

class EventHubService:
    def __init__(self):
        self.config = get_eventhub_config()

    async def send_event(self, event_data: Dict[str, Any], event_type: str = "aiops_event"):
        """Send a single event to Event Hub"""
        producer = self.config.get_producer_client()

        try:
            event_body = {
                "event_type": event_type,
                "timestamp": datetime.utcnow().isoformat(),
                "data": event_data
            }

            async with producer:
                event_data_batch = await producer.create_batch()
                event_data_batch.add(json.dumps(event_body))
                await producer.send_batch(event_data_batch)

            logger.info(f"Sent event of type {event_type} to Event Hub")

        except Exception as e:
            logger.error(f"Failed to send event: {str(e)}")
            raise

    async def send_batch_events(self, events: List[Dict[str, Any]], event_type: str = "aiops_batch"):
        """Send multiple events in a batch"""
        producer = self.config.get_producer_client()

        try:
            async with producer:
                event_data_batch = await producer.create_batch()

                for event_data in events:
                    event_body = {
                        "event_type": event_type,
                        "timestamp": datetime.utcnow().isoformat(),
                        "data": event_data
                    }
                    event_data_batch.add(json.dumps(event_body))

                await producer.send_batch(event_data_batch)

            logger.info(f"Sent batch of {len(events)} events to Event Hub")

        except Exception as e:
            logger.error(f"Failed to send batch events: {str(e)}")
            raise

    async def consume_events(self, callback_func, consumer_group: Optional[str] = None, max_events: int = 100):
        """Consume events from Event Hub with callback processing"""
        consumer = self.config.get_consumer_client(consumer_group)

        try:
            async with consumer:
                async def on_event(partition_context, event):
                    try:
                        event_data = json.loads(event.body_as_str())
                        await callback_func(event_data)
                        await partition_context.update_checkpoint(event)
                    except Exception as e:
                        logger.error(f"Error processing event: {str(e)}")

                await consumer.receive(
                    on_event=on_event,
                    max_batch_size=max_events,
                    starting_position="-1"  # Start from beginning
                )

        except Exception as e:
            logger.error(f"Error consuming events: {str(e)}")
            raise

    async def send_alert(self, alert_data: Dict[str, Any]):
        """Send alert event"""
        await self.send_event(alert_data, "alert")

    async def send_metric(self, metric_data: Dict[str, Any]):
        """Send metric event"""
        await self.send_event(metric_data, "metric")

    async def send_log(self, log_data: Dict[str, Any]):
        """Send log event"""
        await self.send_event(log_data, "log")

def get_eventhub_service() -> EventHubService:
    return EventHubService()