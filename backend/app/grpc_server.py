"""
gRPC server for agent communication
"""
import os
from concurrent import futures
import grpc
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import SessionLocal
from app.models import Device, TelemetryLog, Policy
from app.routers.policies import sign_policy, verify_policy_signature
import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../../agent/shared/proto'))

# Note: In production, generate these from the proto file
# For now, we'll use a simplified implementation

load_dotenv()

class TelemetryService:
    """Telemetry service implementation"""
    
    def SendTelemetry(self, request, context):
        """Handle telemetry batch from agent"""
        db = SessionLocal()
        try:
            device = db.query(Device).filter(Device.device_id == request.device_id).first()
            if not device:
                return {"success": False, "message": "Device not found"}
            
            # Process telemetry entries
            for entry in request.entries:
                log = TelemetryLog(
                    device_id=device.id,
                    process_id=entry.process_id,
                    process_name=entry.process_name,
                    destination_ip=entry.destination_ip if entry.destination_ip else None,
                    destination_port=entry.destination_port if entry.destination_port else None,
                    domain=entry.domain if entry.domain else None,
                    protocol=entry.protocol,
                    bytes_sent=entry.bytes_sent,
                    bytes_received=entry.bytes_received,
                    action_taken=entry.action_taken,
                    rule_applied=entry.rule_applied if entry.rule_applied else None,
                    timestamp=datetime.fromtimestamp(entry.timestamp) if entry.timestamp else datetime.utcnow()
                )
                db.add(log)
            
            db.commit()
            return {"success": True, "message": "Telemetry received"}
        except Exception as e:
            db.rollback()
            return {"success": False, "message": str(e)}
        finally:
            db.close()
    
    def Heartbeat(self, request, context):
        """Handle agent heartbeat"""
        db = SessionLocal()
        try:
            device = db.query(Device).filter(Device.device_id == request.device_id).first()
            if device:
                device.last_seen = datetime.utcnow()
                device.is_online = True
                device.hostname = request.hostname
                device.agent_version = request.agent_version
                db.commit()
                
                # Check for policy updates
                latest_policy = db.query(Policy).filter(
                    Policy.device_id == device.id,
                    Policy.is_active == True
                ).order_by(Policy.signed_at.desc()).first()
                
                policy_updated = False
                if latest_policy and latest_policy.deployed_at is None:
                    policy_updated = True
                
                return {"success": True, "policy_updated": policy_updated}
            else:
                return {"success": False, "policy_updated": False}
        except Exception as e:
            return {"success": False, "policy_updated": False, "message": str(e)}
        finally:
            db.close()


class PolicyService:
    """Policy service implementation"""
    
    def GetPolicy(self, request, context):
        """Get policy for device"""
        db = SessionLocal()
        try:
            device = db.query(Device).filter(Device.device_id == request.device_id).first()
            if not device:
                return None
            
            # Get latest policy
            policy = db.query(Policy).filter(
                Policy.device_id == device.id,
                Policy.is_active == True
            ).order_by(Policy.signed_at.desc()).first()
            
            if policy:
                return {
                    "policy_id": policy.policy_id,
                    "device_id": request.device_id,
                    "rules": policy.policy_data.get("rules", []),
                    "signature": policy.signature,
                    "generated_at": policy.signed_at.isoformat()
                }
            return None
        except Exception as e:
            return None
        finally:
            db.close()
    
    def RegisterDevice(self, request, context):
        """Register a new device"""
        db = SessionLocal()
        try:
            device = db.query(Device).filter(Device.device_id == request.device_id).first()
            if device:
                device.last_seen = datetime.utcnow()
                device.is_online = True
            else:
                device = Device(
                    device_id=request.device_id,
                    hostname=request.hostname,
                    platform=request.platform,
                    ip_address=request.ip_address if request.ip_address else None,
                    mac_address=request.mac_address if request.mac_address else None,
                    agent_version=request.agent_version,
                    is_online=True
                )
                db.add(device)
            
            db.commit()
            return {"success": True, "message": "Device registered"}
        except Exception as e:
            db.rollback()
            return {"success": False, "message": str(e)}
        finally:
            db.close()


def serve():
    """Start gRPC server"""
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    # Note: In production, use proper proto-generated stubs
    # telemetry_pb2_grpc.add_TelemetryServiceServicer_to_server(
    #     TelemetryService(), server
    # )
    # policy_pb2_grpc.add_PolicyServiceServicer_to_server(
    #     PolicyService(), server
    # )
    
    port = os.getenv("GRPC_PORT", "50051")
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    print(f"gRPC server started on port {port}")
    server.wait_for_termination()


if __name__ == "__main__":
    serve()

