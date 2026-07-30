import asyncio
from typing import Dict, List, Callable, Any, Awaitable
import logging

logger = logging.getLogger("EventBus")

class Event:
    def __init__(self, event_type: str, data: Dict[str, Any] = None):
        self.event_type = event_type
        self.data = data or {}

class EventBus:
    def __init__(self):
        self._listeners: Dict[str, List[Callable[[Event], Awaitable[None]]]] = {}

    def subscribe(self, event_type: str, listener: Callable[[Event], Awaitable[None]]):
        if event_type not in self._listeners:
            self._listeners[event_type] = []
        self._listeners[event_type].append(listener)

    async def publish(self, event: Event):
        if event.event_type not in self._listeners:
            return
        tasks = []
        for listener in self._listeners[event.event_type]:
            tasks.append(asyncio.create_task(listener(event)))
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

event_bus = EventBus()
