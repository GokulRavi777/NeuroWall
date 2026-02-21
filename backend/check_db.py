from app.database import SessionLocal, engine
from app.models import TelemetryLog, Device, User
import os

# Override for local execution if needed
os.environ["DATABASE_URL"] = "postgresql+psycopg://neurowall:password@localhost:5432/neurowall"

db = SessionLocal()

try:
    user_count = db.query(User).count()
    device_count = db.query(Device).count()
    log_count = db.query(TelemetryLog).count()
    
    print(f"Users: {user_count}")
    print(f"Devices: {device_count}")
    print(f"Logs: {log_count}")
    
    if log_count > 0:
        last_log = db.query(TelemetryLog).order_by(TelemetryLog.timestamp.desc()).first()
        print(f"Last Log: {last_log.process_name} at {last_log.timestamp}")
        
except Exception as e:
    print(f"Error: {e}")
finally:
    db.close()
