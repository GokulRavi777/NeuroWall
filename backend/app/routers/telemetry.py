"""
Telemetry collection routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime, timedelta

from app.database import get_db
from app.models import TelemetryLog, User
from app.schemas import TelemetryLogCreate, TelemetryLogResponse
from app.auth import get_current_user
from app.tasks import process_telemetry_task

router = APIRouter()


@router.post("/", response_model=TelemetryLogResponse, status_code=status.HTTP_201_CREATED)
async def create_telemetry_log(
    log_data: TelemetryLogCreate,
    db: Session = Depends(get_db)
):
    """Create a telemetry log (called by agent)"""
    # Create log entry
    db_log = TelemetryLog(**log_data.dict())
    if not db_log.timestamp:
        db_log.timestamp = datetime.utcnow()
    
    db.add(db_log)
    db.commit()
    db.refresh(db_log)
    
    # Queue ML processing task
    process_telemetry_task.delay(db_log.id)
    
    return db_log


@router.post("/batch", status_code=status.HTTP_201_CREATED)
async def create_telemetry_logs_batch(
    logs: List[TelemetryLogCreate],
    db: Session = Depends(get_db)
):
    """Create multiple telemetry logs in batch (called by agent)"""
    db_logs = []
    for log_data in logs:
        db_log = TelemetryLog(**log_data.dict())
        if not db_log.timestamp:
            db_log.timestamp = datetime.utcnow()
        db_logs.append(db_log)
    
    db.add_all(db_logs)
    db.commit()
    
    # Queue ML processing for all logs
    for db_log in db_logs:
        process_telemetry_task.delay(db_log.id)
    
    return {"created": len(db_logs)}


@router.get("/", response_model=List[TelemetryLogResponse])
async def list_telemetry_logs(
    device_id: int = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List telemetry logs"""
    query = db.query(TelemetryLog)
    if device_id:
        query = query.filter(TelemetryLog.device_id == device_id)
    logs = query.order_by(TelemetryLog.timestamp.desc()).offset(skip).limit(limit).all()
    return logs


@router.get("/stats")
async def get_telemetry_stats(
    device_id: int = None,
    hours: int = 24,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get telemetry statistics"""
    since = datetime.utcnow() - timedelta(hours=hours)
    query = db.query(TelemetryLog).filter(TelemetryLog.timestamp >= since)
    
    if device_id:
        query = query.filter(TelemetryLog.device_id == device_id)
    
    total_logs = query.count()
    allowed = query.filter(TelemetryLog.action_taken == "allow").count()
    denied = query.filter(TelemetryLog.action_taken == "deny").count()
    anomalies = query.filter(TelemetryLog.is_anomaly == True).count()
    
    return {
        "total_logs": total_logs,
        "allowed": allowed,
        "denied": denied,
        "anomalies": anomalies,
        "time_range_hours": hours
    }

