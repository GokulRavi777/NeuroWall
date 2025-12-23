
import os
import sys
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load env vars
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://neurowall:password@localhost:5432/neurowall")

def update_schema():
    print(f"Connecting to {DATABASE_URL}...")
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            # Check if columns exist
            result = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='telemetry_logs' AND column_name='source_ip';"))
            if result.fetchone():
                print("Column 'source_ip' already exists.")
            else:
                print("Adding 'source_ip' column...")
                conn.execute(text("ALTER TABLE telemetry_logs ADD COLUMN source_ip VARCHAR(45);"))
                conn.commit()
                print("Added 'source_ip'.")

            result = conn.execute(text("SELECT column_name FROM information_schema.columns WHERE table_name='telemetry_logs' AND column_name='source_port';"))
            if result.fetchone():
                print("Column 'source_port' already exists.")
            else:
                print("Adding 'source_port' column...")
                conn.execute(text("ALTER TABLE telemetry_logs ADD COLUMN source_port INTEGER;"))
                conn.commit()
                print("Added 'source_port'.")
                
        print("Schema update completed successfully.")
    except Exception as e:
        print(f"Error updating schema: {e}")

if __name__ == "__main__":
    update_schema()
