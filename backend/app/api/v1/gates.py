"""Gate management endpoints."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.deps import get_database
from app.db import crud
from app.schemas import GateCreate, GateResponse

router = APIRouter(prefix="/gates", tags=["gates"])


@router.post("/", response_model=GateResponse, status_code=status.HTTP_201_CREATED)
def create_gate(gate: GateCreate, db: Session = Depends(get_database)):
    """Create a new toll gate."""
    # Check if gate code already exists
    existing = crud.get_gate_by_code(db, gate.code)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Gate with code '{gate.code}' already exists"
        )
    
    return crud.create_gate(
        db=db,
        code=gate.code,
        name=gate.name,
        latitude=gate.latitude,
        longitude=gate.longitude
    )


@router.get("/", response_model=List[GateResponse])
def list_gates(db: Session = Depends(get_database)):
    """List all toll gates."""
    return crud.get_all_gates(db)


@router.get("/{gate_id}", response_model=GateResponse)
def get_gate(gate_id: int, db: Session = Depends(get_database)):
    """Get a specific gate by ID."""
    gate = crud.get_gate_by_id(db, gate_id)
    if not gate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Gate {gate_id} not found"
        )
    return gate


@router.get("/code/{gate_code}", response_model=GateResponse)
def get_gate_by_code(gate_code: str, db: Session = Depends(get_database)):
    """Get a specific gate by code."""
    gate = crud.get_gate_by_code(db, gate_code)
    if not gate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Gate with code '{gate_code}' not found"
        )
    return gate
