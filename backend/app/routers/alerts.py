"""
Alert management routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.models import Alert, User
from app.schemas import AlertResponse, AlertAcknowledge
from app.auth import get_current_user
from app.websocket import websocket_manager

router = APIRouter()


@router.post("/", response_model=AlertResponse, status_code=status.HTTP_201_CREATED)
async def create_alert_endpoint(
    alert_data: dict,
    db: Session = Depends(get_db)
):
    """Create an alert (called by ML engine)"""
    from app.schemas import AlertCreate
    alert_create = AlertCreate(**alert_data)
    
    db_alert = Alert(**alert_create.dict())
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    
    # Broadcast alert via WebSocket
    await websocket_manager.broadcast_alert(alert_create.dict())
    
    return db_alert


@router.get("/", response_model=List[AlertResponse])
async def list_alerts(
    device_id: int = None,
    severity: str = None,
    acknowledged: bool = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List alerts"""
    query = db.query(Alert)
    
    if device_id:
        query = query.filter(Alert.device_id == device_id)
    if severity:
        query = query.filter(Alert.severity == severity)
    if acknowledged is not None:
        query = query.filter(Alert.is_acknowledged == acknowledged)
    
    alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()
    return alerts


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific alert"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    return alert


@router.patch("/{alert_id}/acknowledge", response_model=AlertResponse)
async def acknowledge_alert(
    alert_id: int,
    acknowledge_data: AlertAcknowledge,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Acknowledge an alert"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Alert not found"
        )
    
    alert.is_acknowledged = acknowledge_data.is_acknowledged
    if acknowledge_data.is_acknowledged:
        alert.acknowledged_by = current_user.id
        alert.acknowledged_at = datetime.utcnow()
    
    db.commit()
    db.refresh(alert)
    return alert

