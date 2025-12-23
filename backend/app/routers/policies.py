"""
Policy management routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
import json
import hashlib
import hmac
import os
from dotenv import load_dotenv

from app.database import get_db
from app.models import Policy, Rule, Device, User
from app.schemas import PolicyResponse
from app.auth import get_current_user

load_dotenv()

router = APIRouter()

AGENT_SECRET_KEY = os.getenv("AGENT_SECRET_KEY", "agent-secret-key-change-in-production")


def sign_policy(policy_data: dict) -> str:
    """Sign a policy using HMAC"""
    policy_json = json.dumps(policy_data, sort_keys=True)
    signature = hmac.new(
        AGENT_SECRET_KEY.encode(),
        policy_json.encode(),
        hashlib.sha256
    ).hexdigest()
    return signature


def verify_policy_signature(policy_data: dict, signature: str) -> bool:
    """Verify a policy signature"""
    expected_signature = sign_policy(policy_data)
    return hmac.compare_digest(expected_signature, signature)


@router.post("/generate", response_model=PolicyResponse)
async def generate_policy(
    device_id: int,
    rule_ids: List[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate and sign a policy for a device"""
    device = db.query(Device).filter(Device.id == device_id).first()
    if not device:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Device not found"
        )
    
    # Get rules for device
    if rule_ids:
        rules = db.query(Rule).filter(
            Rule.id.in_(rule_ids),
            Rule.is_active == True
        ).all()
    else:
        # Get all applicable rules (global + device-specific)
        rules = db.query(Rule).filter(
            Rule.is_active == True,
            ((Rule.scope == "global") | (Rule.device_id == device_id))
        ).order_by(Rule.priority).all()
    
    # Build policy data
    policy_data = {
        "device_id": device.device_id,
        "rules": [
            {
                "id": rule.id,
                "name": rule.name,
                "action": rule.action.value,
                "destination_ip": rule.destination_ip,
                "destination_port": rule.destination_port,
                "domain": rule.domain,
                "protocol": rule.protocol,
                "application_id": rule.application_id,
                "priority": rule.priority
            }
            for rule in rules
        ],
        "generated_at": datetime.utcnow().isoformat()
    }
    
    # Sign policy
    signature = sign_policy(policy_data)
    
    # Create policy record
    policy_id = hashlib.sha256(
        f"{device.device_id}_{datetime.utcnow().isoformat()}".encode()
    ).hexdigest()[:16]
    
    db_policy = Policy(
        policy_id=policy_id,
        device_id=device_id,
        policy_data=policy_data,
        signature=signature
    )
    db.add(db_policy)
    db.commit()
    db.refresh(db_policy)
    
    return db_policy


@router.get("/device/{device_id}", response_model=List[PolicyResponse])
async def get_device_policies(
    device_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all policies for a device"""
    policies = db.query(Policy).filter(
        Policy.device_id == device_id
    ).order_by(Policy.signed_at.desc()).all()
    return policies


@router.get("/{policy_id}", response_model=PolicyResponse)
async def get_policy(
    policy_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific policy"""
    policy = db.query(Policy).filter(Policy.policy_id == policy_id).first()
    if not policy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Policy not found"
        )
    return policy


@router.post("/{policy_id}/deploy")
async def deploy_policy(
    policy_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Mark a policy as deployed"""
    policy = db.query(Policy).filter(Policy.policy_id == policy_id).first()
    if not policy:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Policy not found"
        )
    
    policy.deployed_at = datetime.utcnow()
    policy.is_active = True
    db.commit()
    
    return {"status": "deployed", "policy_id": policy_id}

