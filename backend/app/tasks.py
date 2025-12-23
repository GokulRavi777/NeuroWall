"""
Celery tasks for background processing
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../'))

from app.celery_app import celery_app
from app.database import SessionLocal
from app.models import TelemetryLog, Alert, AlertSeverity
from ml.anomaly_detector import AnomalyDetector
from datetime import datetime


@celery_app.task(name="process_telemetry")
def process_telemetry_task(log_id: int):
    """
    Process telemetry log for anomaly detection
    This task is called asynchronously after a telemetry log is created
    """
    db = SessionLocal()
    try:
        # Get telemetry log
        log = db.query(TelemetryLog).filter(TelemetryLog.id == log_id).first()
        if not log:
            return
        
        # Initialize anomaly detector
        detector = AnomalyDetector()
        
        # Get device's recent telemetry for baseline
        recent_logs = db.query(TelemetryLog).filter(
            TelemetryLog.device_id == log.device_id,
            TelemetryLog.id != log_id
        ).order_by(TelemetryLog.timestamp.desc()).limit(1000).all()
        
        # Extract features
        features = detector.extract_features(log)
        
        # Calculate Z-score
        z_score, baseline_mean, baseline_std = detector.calculate_z_score(
            features,
            recent_logs,
            log.device_id
        )
        
        # Update log
        log.z_score = z_score
        log.is_anomaly = abs(z_score) > detector.threshold
        
        # Create alert if anomaly
        if log.is_anomaly:
            severity = AlertSeverity.LOW
            if abs(z_score) >= 3.0:
                severity = AlertSeverity.CRITICAL
            elif abs(z_score) >= 2.5:
                severity = AlertSeverity.HIGH
            elif abs(z_score) >= 2.0:
                severity = AlertSeverity.MEDIUM
            
            alert = Alert(
                device_id=log.device_id,
                telemetry_log_id=log.id,
                severity=severity,
                title=f"Anomaly detected: {log.process_name}",
                description=f"Z-score: {z_score:.2f} | Destination: {log.destination_ip or log.domain}",
                z_score=z_score,
                baseline_mean=baseline_mean,
                baseline_std=baseline_std
            )
            db.add(alert)
            db.commit()
            
            # Broadcast alert via WebSocket (async call)
            # Note: In production, use a proper async task queue or message broker
            try:
                import asyncio
                from app.websocket import websocket_manager
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                loop.run_until_complete(websocket_manager.broadcast_alert({
                    "device_id": log.device_id,
                    "telemetry_log_id": log.id,
                    "severity": severity.value,
                    "title": alert.title,
                    "description": alert.description,
                    "z_score": z_score,
                    "baseline_mean": baseline_mean,
                    "baseline_std": baseline_std,
                    "created_at": datetime.utcnow().isoformat(),
                }))
                loop.close()
            except Exception as e:
                print(f"Failed to broadcast alert: {e}")
        
        db.commit()
        
    except Exception as e:
        print(f"Error processing telemetry: {e}")
        db.rollback()
    finally:
        db.close()

