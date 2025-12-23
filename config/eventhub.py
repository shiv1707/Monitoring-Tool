"""
Event Hub Configuration for AIOps Assistant
"""
import os
import logging
from typing import Optional
from azure.eventhub import EventHubConsumerClient, EventHubProducerClient

logger = logging.getLogger(__name__)

class EventHubConfig:
    _instance = None
    _initialized = False

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EventHubConfig, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self._setup_config()
            self._initialized = True

    def _setup_config(self):
        self.connection_string = os.getenv("EVENTHUB_CONNECTION_STRING")
        self.eventhub_name = os.getenv("EVENTHUB_NAME", "aiops-events")
        self.consumer_group = os.getenv("EVENTHUB_CONSUMER_GROUP", "$Default")

        if not self.connection_string:
            raise ValueError("EVENTHUB_CONNECTION_STRING is required")

    def get_consumer_client(self, consumer_group: Optional[str] = None) -> EventHubConsumerClient:
        group = consumer_group or self.consumer_group
        return EventHubConsumerClient.from_connection_string(
            conn_str=self.connection_string,
            consumer_group=group,
            eventhub_name=self.eventhub_name
        )

    def get_producer_client(self) -> EventHubProducerClient:
        return EventHubProducerClient.from_connection_string(
            conn_str=self.connection_string,
            eventhub_name=self.eventhub_name
        )

def get_eventhub_config() -> EventHubConfig:
    return EventHubConfig()