import asyncio
from typing import Dict, Any
from company.core.events import event_bus, Event
from company.core.cos_logging import DepartmentLogger

class BaseDepartment:
    def __init__(self, name: str):
        self.name = name
        self.logger = DepartmentLogger(name)
        self.is_running = False

    async def start(self):
        self.is_running = True
        self.logger.info(f"Department {self.name} started.")
        await self.on_start()

    async def stop(self):
        self.is_running = False
        self.logger.info(f"Department {self.name} stopped.")
        await self.on_stop()

    async def on_start(self):
        pass

    async def on_stop(self):
        pass

    def subscribe(self, event_type: str, handler):
        event_bus.subscribe(event_type, handler)

    async def publish(self, event_type: str, data: Dict[str, Any] = None):
        self.logger.info(f"Publishing event: {event_type}", log_type="event")
        await event_bus.publish(Event(event_type, data))
