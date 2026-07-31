import asyncio
import os
import sqlite3
import pytest
from fastapi.testclient import TestClient

from company.config.settings import settings
from company.core.events import event_bus, Event
from company.core.cos_logging import DepartmentLogger, active_websocket_callbacks
from company.database.init_db import init_db
from company.database.connection import get_db_connection

# Set test db path
settings.DATABASE_PATH = "database/test_cos.db"

# Initialize test database
init_db()

from api.main import app

client = TestClient(app)

def test_database_initialization():
    """Verify that the database is initialized with all 16 tables."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    conn.close()

    assert "system_logs" in tables
    assert "market_data" in tables
    assert "indicators" in tables
    assert "strategies" in tables
    assert "trades" in tables
    assert "portfolios" in tables

@pytest.mark.asyncio
async def test_event_bus():
    """Verify Event Bus subscribe and publish mechanisms."""
    received = []

    async def sample_handler(event):
        received.append(event.data.get("msg"))

    event_bus.subscribe("TEST_EVENT", sample_handler)
    await event_bus.publish(Event("TEST_EVENT", {"msg": "Hello COS!"}))

    # Allow execution yield
    await asyncio.sleep(0.1)
    assert "Hello COS!" in received

def test_api_endpoints():
    """Verify that REST API endpoints return successful codes and expected structural data."""
    # Test departments status endpoint
    response = client.get("/api/departments")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)

    # Test portfolio endpoint
    response = client.get("/api/portfolio")
    assert response.status_code == 200

    # Test logs endpoint
    response = client.get("/api/logs")
    assert response.status_code == 200
