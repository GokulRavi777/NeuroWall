"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models import RuleScope, RuleAction, AlertSeverity


# User schemas
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    is_admin: bool = False


class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool
    is_admin: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Auth schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


# Device schemas
class DeviceCreate(BaseModel):
    device_id: str
    hostname: str
    platform: str
    ip_address: Optional[str] = None
    mac_address: Optional[str] = None
    agent_version: Optional[str] = None


class DeviceResponse(BaseModel):
    id: int
    device_id: str
    hostname: str
    platform: str
    ip_address: Optional[str]
    mac_address: Optional[str]
    agent_version: Optional[str]
    last_seen: datetime
    is_online: bool
    created_at: datetime

    class Config:
        from_attributes = True


# Application schemas
class ApplicationCreate(BaseModel):
    name: str
    path: str
    executable_hash: Optional[str] = None
    platform: str


class ApplicationResponse(BaseModel):
    id: int
    name: str
    path: str
    executable_hash: Optional[str]
    platform: str
    created_at: datetime

    class Config:
        from_attributes = True


# Rule schemas
class RuleCreate(BaseModel):
    name: str
    description: Optional[str] = None
    scope: RuleScope
    action: RuleAction
    destination_ip: Optional[str] = None
    destination_port: Optional[int] = None
    domain: Optional[str] = None
    protocol: Optional[str] = None
    device_id: Optional[int] = None
    application_id: Optional[int] = None
    priority: int = 100


class RuleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    action: Optional[RuleAction] = None
    destination_ip: Optional[str] = None
    destination_port: Optional[int] = None
    domain: Optional[str] = None
    protocol: Optional[str] = None
    priority: Optional[int] = None
    is_active: Optional[bool] = None


class RuleResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    scope: RuleScope
    action: RuleAction
    destination_ip: Optional[str]
    destination_port: Optional[int]
    domain: Optional[str]
    protocol: Optional[str]
    device_id: Optional[int]
    application_id: Optional[int]
    priority: int
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


# Policy schemas
class PolicyCreate(BaseModel):
    device_id: Optional[int] = None
    rule_id: Optional[int] = None
    policy_data: Dict[str, Any]


class PolicyResponse(BaseModel):
    id: int
    policy_id: str
    device_id: Optional[int]
    rule_id: Optional[int]
    policy_data: Dict[str, Any]
    signature: str
    signed_at: datetime
    deployed_at: Optional[datetime]
    is_active: bool

    class Config:
        from_attributes = True


# Telemetry schemas
class TelemetryLogCreate(BaseModel):
    device_id: int
    application_id: Optional[int] = None
    process_id: int
    process_name: str
    source_ip: Optional[str] = None
    source_port: Optional[int] = None
    destination_ip: Optional[str] = None
    destination_port: Optional[int] = None
    domain: Optional[str] = None
    protocol: str
    bytes_sent: int = 0
    bytes_received: int = 0
    action_taken: str
    rule_applied: Optional[int] = None
    timestamp: Optional[datetime] = None


class TelemetryLogResponse(BaseModel):
    id: int
    device_id: int
    application_id: Optional[int]
    process_id: int
    process_name: str
    source_ip: Optional[str]
    source_port: Optional[int]
    destination_ip: Optional[str]
    destination_port: Optional[int]
    domain: Optional[str]
    protocol: str
    bytes_sent: int
    bytes_received: int
    action_taken: str
    rule_applied: Optional[int]
    timestamp: datetime
    z_score: Optional[float]
    is_anomaly: bool

    class Config:
        from_attributes = True


# Alert schemas
class AlertCreate(BaseModel):
    device_id: int
    telemetry_log_id: Optional[int] = None
    severity: AlertSeverity
    title: str
    description: str
    z_score: float
    baseline_mean: Optional[float] = None
    baseline_std: Optional[float] = None


class AlertResponse(BaseModel):
    id: int
    device_id: int
    telemetry_log_id: Optional[int]
    severity: AlertSeverity
    title: str
    description: str
    z_score: float
    baseline_mean: Optional[float]
    baseline_std: Optional[float]
    is_acknowledged: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AlertAcknowledge(BaseModel):
    is_acknowledged: bool = True

