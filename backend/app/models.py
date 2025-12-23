"""
Database models for NeuroWall
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey, Text, Float, JSON, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum
from app.database import Base


class RuleScope(enum.Enum):
    """Rule scope enumeration"""
    GLOBAL = "global"
    DEVICE = "device"
    APPLICATION = "application"


class RuleAction(enum.Enum):
    """Rule action enumeration"""
    ALLOW = "allow"
    DENY = "deny"


class AlertSeverity(enum.Enum):
    """Alert severity enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class User(Base):
    """User model for authentication and RBAC"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    rules = relationship("Rule", back_populates="created_by_user")


class Device(Base):
    """Device/Endpoint model"""
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String(100), unique=True, index=True, nullable=False)
    hostname = Column(String(255), nullable=False)
    platform = Column(String(50), nullable=False)  # windows, linux
    ip_address = Column(String(45), nullable=True)
    mac_address = Column(String(17), nullable=True)
    agent_version = Column(String(50), nullable=True)
    last_seen = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    is_online = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    telemetry_logs = relationship("TelemetryLog", back_populates="device")
    rules = relationship("Rule", back_populates="device")
    policies = relationship("Policy", back_populates="device")
    alerts = relationship("Alert", back_populates="device")


class Application(Base):
    """Application/Process model"""
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    path = Column(String(512), nullable=False)
    executable_hash = Column(String(64), nullable=True)  # SHA256
    platform = Column(String(50), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    rules = relationship("Rule", back_populates="application")
    telemetry_logs = relationship("TelemetryLog", back_populates="application")


class Rule(Base):
    """Firewall rule model"""
    __tablename__ = "rules"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    scope = Column(SQLEnum(RuleScope), nullable=False, default=RuleScope.GLOBAL)
    action = Column(SQLEnum(RuleAction), nullable=False)
    
    # Rule conditions
    destination_ip = Column(String(45), nullable=True)
    destination_port = Column(Integer, nullable=True)
    domain = Column(String(255), nullable=True)
    protocol = Column(String(10), nullable=True)  # tcp, udp, icmp, any
    
    # Scope references
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=True)
    
    # Metadata
    priority = Column(Integer, default=100)  # Lower = higher priority
    is_active = Column(Boolean, default=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    device = relationship("Device", back_populates="rules")
    application = relationship("Application", back_populates="rules")
    created_by_user = relationship("User", back_populates="rules")
    policies = relationship("Policy", back_populates="rule")


class Policy(Base):
    """Policy model - signed rules for agents"""
    __tablename__ = "policies"

    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(String(100), unique=True, index=True, nullable=False)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=True)
    rule_id = Column(Integer, ForeignKey("rules.id"), nullable=True)
    
    # Policy content (JSON)
    policy_data = Column(JSON, nullable=False)
    
    # Signing
    signature = Column(Text, nullable=False)
    signed_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Deployment
    deployed_at = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    device = relationship("Device", back_populates="policies")
    rule = relationship("Rule", back_populates="policies")


class TelemetryLog(Base):
    """Telemetry log from agents"""
    __tablename__ = "telemetry_logs"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=True)
    
    # Flow information
    process_id = Column(Integer, nullable=False)
    process_name = Column(String(255), nullable=False)
    source_ip = Column(String(45), nullable=True)
    source_port = Column(Integer, nullable=True)
    destination_ip = Column(String(45), nullable=True)
    destination_port = Column(Integer, nullable=True)
    domain = Column(String(255), nullable=True)
    protocol = Column(String(10), nullable=False)
    
    # Metrics
    bytes_sent = Column(Integer, default=0)
    bytes_received = Column(Integer, default=0)
    
    # Decision
    action_taken = Column(String(10), nullable=False)  # allow, deny
    rule_applied = Column(Integer, ForeignKey("rules.id"), nullable=True)
    
    # Timestamp
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Anomaly detection
    z_score = Column(Float, nullable=True)
    is_anomaly = Column(Boolean, default=False)
    
    # Relationships
    device = relationship("Device", back_populates="telemetry_logs")
    application = relationship("Application", back_populates="telemetry_logs")


class Alert(Base):
    """Anomaly alert model"""
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=False)
    telemetry_log_id = Column(Integer, ForeignKey("telemetry_logs.id"), nullable=True)
    
    # Alert details
    severity = Column(SQLEnum(AlertSeverity), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    
    # Anomaly metrics
    z_score = Column(Float, nullable=False)
    baseline_mean = Column(Float, nullable=True)
    baseline_std = Column(Float, nullable=True)
    
    # Status
    is_acknowledged = Column(Boolean, default=False)
    acknowledged_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    acknowledged_at = Column(DateTime(timezone=True), nullable=True)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # Relationships
    device = relationship("Device", back_populates="alerts")

