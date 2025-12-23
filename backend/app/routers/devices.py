"""
Device management routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime

from app.database import get_db
from app.models import Device, User
from app.schemas import DeviceCreate, DeviceResponse
from app.auth import get_current_user

router = APIRouter()


@router.post("/", response_model=DeviceResponse, status_code=status.HTTP_201_CREATED)
async def register_device(
    device_data: DeviceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Register a new device/endpoint"""
    # Check if device already exists
    db_device = db.query(Device).filter(Device.device_id == device_data.device_id).first()
    if db_device:
        # Update last_seen
        db_device.last_seen = datetime.utcnow()
        db_device.is_online = True
        db.commit()
        db.refresh(db_device)
        return db_device
    
    # Create new device
    db_device = Device(**device_data.dict())
    db_device.is_online = True
    db.add(db_device)
    db.commit()
    db.refresh(db_device)
    return db_device


@router.get("/", response_model=List[DeviceResponse])
async def list_devices(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List all devices"""
    devices = db.query(Device).offset(skip).limit(limit).all()
    return devices


@router.get("/{device_id}", response_model=DeviceResponse)
async def get_device(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific device"""
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    return device


@router.post("/{device_id}/heartbeat")
async def device_heartbeat(
    device_id: str,
    db: Session = Depends(get_db)
):
    """Update device heartbeat (called by agent)"""
    device = db.query(Device).filter(Device.device_id == device_id).first()
    if device:
        device.last_seen = datetime.utcnow()
        device.is_online = True
        db.commit()
    return {"status": "ok"}

