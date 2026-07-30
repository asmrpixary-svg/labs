import asyncio
import os
import sqlite3
import datetime
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import List, Dict, Any

from company.config.settings import settings
from company.core.cos_logging import active_websocket_callbacks
from company.database.connection import get_db_connection

# Import all departments to run them in our ASGI life cycle
from company.departments.market_dept import MarketDepartment
from company.departments.technical_dept import TechnicalDepartment
from company.departments.strategy_dept import StrategyDepartment
from company.departments.risk_dept import RiskDepartment
from company.departments.portfolio_dept import PortfolioDepartment
from company.departments.trade_dept import TradeDepartment
from company.departments.learning_dept import LearningDepartment
from company.departments.report_dept import ReportDepartment
from company.departments.news_dept import NewsDepartment
from company.departments.monitoring_dept import MonitoringDepartment
from company.departments.security_dept import SecurityDepartment
from company.departments.scheduler_dept import SchedulerDepartment
from company.departments.emergency_stop_dept import EmergencyStopDepartment

app = FastAPI(title="Company Operating System (COS) API")

# Store instances of departments
departments_instances = {}

# Keep track of active WebSocket connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: Dict[str, Any]):
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection)

manager = ConnectionManager()

# Define the callback function that logging engine will call
async def log_broadcast_callback(log_payload: Dict[str, Any]):
    await manager.broadcast({
        "event": "log_received",
        "data": log_payload
    })

active_websocket_callbacks.append(log_broadcast_callback)

@app.on_event("startup")
async def startup_event():
    # Instantiate departments
    departments_instances["Market_Dept"] = MarketDepartment()
    departments_instances["Technical_Dept"] = TechnicalDepartment()
    departments_instances["Strategy_Dept"] = StrategyDepartment()
    departments_instances["Risk_Dept"] = RiskDepartment()
    departments_instances["Portfolio_Dept"] = PortfolioDepartment()
    departments_instances["Trade_Dept"] = TradeDepartment()
    departments_instances["Learning_Dept"] = LearningDepartment()
    departments_instances["Report_Dept"] = ReportDepartment()
    departments_instances["News_Dept"] = NewsDepartment()
    departments_instances["Monitoring_Dept"] = MonitoringDepartment()
    departments_instances["Security_Dept"] = SecurityDepartment()
    departments_instances["Scheduler_Dept"] = SchedulerDepartment()
    departments_instances["EmergencyStop_Dept"] = EmergencyStopDepartment()

    # Start all departments asynchronously
    for name, dept in departments_instances.items():
        await dept.start()

@app.on_event("shutdown")
async def shutdown_event():
    for name, dept in departments_instances.items():
        await dept.stop()

# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Keep connection open
        while True:
            data = await websocket.receive_text()
            # If dashboard requests some action, we can handle it here
    except WebSocketDisconnect:
        manager.disconnect(websocket)

# REST API Endpoints
@app.get("/api/departments")
async def get_departments_status():
    status_list = []
    for name, dept in departments_instances.items():
        status_list.append({
            "name": name,
            "is_running": dept.is_running
        })
    return status_list

@app.get("/api/logs")
async def get_logs(limit: int = 100):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, department, log_level, message, log_type, timestamp
            FROM system_logs
            ORDER BY id DESC LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        logs = [dict(row) for row in rows]
        conn.close()
        return logs
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/trades")
async def get_trades(limit: int = 50):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, symbol, direction, entry_price, exit_price, amount, pnl, commission, status, strategy_name, timestamp
            FROM trades
            ORDER BY id DESC LIMIT ?
        """, (limit,))
        rows = cursor.fetchall()
        trades = [dict(row) for row in rows]
        conn.close()
        return trades
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/portfolio")
async def get_portfolio():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT asset, balance, allocated, timestamp FROM portfolios")
        rows = cursor.fetchall()
        portfolio = [dict(row) for row in rows]
        conn.close()
        return portfolio
    except Exception as e:
        return {"error": str(e)}

@app.get("/api/strategies")
async def get_strategies():
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, strategy_name, is_active, priority, win_rate, timestamp FROM strategies")
        rows = cursor.fetchall()
        strategies = [dict(row) for row in rows]
        conn.close()
        return strategies
    except Exception as e:
        return {"error": str(e)}

# Serve HTML Dashboard directly
@app.get("/")
async def get_dashboard():
    dashboard_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "index.html"))
    if os.path.exists(dashboard_path):
        return FileResponse(dashboard_path)
    return HTMLResponse("<h1>Dashboard Not Found</h1><p>Please create index.html in the /dashboard directory.</p>")
