"""
NeuroWall Backend - Main Application Entry Point
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
import uvicorn
import os

from app.database import engine, Base, get_db
from app.routers import auth, rules, devices, telemetry, alerts, policies, websocket_router
from app.websocket import websocket_manager
from app.celery_app import celery_app


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    # Startup
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown
    pass


app = FastAPI(
    title="NeuroWall API",
    description="AI-Driven Per-Application Firewall for Endpoint Security",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware — reads from ALLOWED_ORIGINS env var (comma-separated)
# Defaults include localhost (dev) and all vercel.app subdomains (production)
_default_origins = [
    "http://localhost:3000",
    "http://localhost:3001",
    "https://*.vercel.app",
]
_env_origins = os.getenv("ALLOWED_ORIGINS", "")
allowed_origins = (
    [o.strip() for o in _env_origins.split(",") if o.strip()]
    if _env_origins
    else _default_origins
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["Authentication"])
app.include_router(rules.router, prefix="/api/v1/rules", tags=["Rules"])
app.include_router(devices.router, prefix="/api/v1/devices", tags=["Devices"])
app.include_router(telemetry.router, prefix="/api/v1/telemetry", tags=["Telemetry"])
app.include_router(alerts.router, prefix="/api/v1/alerts", tags=["Alerts"])
app.include_router(policies.router, prefix="/api/v1/policies", tags=["Policies"])
app.include_router(websocket_router.router, tags=["WebSocket"])


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "NeuroWall API",
        "version": "1.0.0",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
    
    
    

