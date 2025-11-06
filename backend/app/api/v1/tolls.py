"""Toll calculation and trip management endpoints."""
from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.deps import get_database
from app.db import crud
from app.db.models import TripStatus, VehicleType
from app.schemas import (
    TripResponse, TollCalculationRequest, TollCalculationResponse,
    DailySummary, GateSummary
)

router = APIRouter(prefix="/tolls", tags=["tolls"])


@router.get("/trips", response_model=List[TripResponse])
def list_trips(
    plate: Optional[str] = None,
    status_filter: Optional[TripStatus] = Query(None, alias="status"),
    limit: int = 100,
    db: Session = Depends(get_database)
):
    """
    List trips with optional filters.
    """
    if plate:
        trips = crud.get_trips_by_plate(db, plate, limit)
    elif status_filter:
        trips = crud.get_trips_by_status(db, status_filter, limit)
    else:
        trips = db.query(crud.Trip).order_by(
            crud.Trip.entry_time.desc()
        ).limit(limit).all()
    
    return trips


@router.get("/trips/{trip_id}", response_model=TripResponse)
def get_trip(trip_id: int, db: Session = Depends(get_database)):
    """Get a specific trip by ID."""
    trip = db.query(crud.Trip).filter(crud.Trip.id == trip_id).first()
    
    if not trip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Trip {trip_id} not found"
        )
    
    return trip


@router.post("/calculate", response_model=TollCalculationResponse)
def calculate_toll(
    request: TollCalculationRequest,
    db: Session = Depends(get_database)
):
    """
    Calculate toll fare for a route.
    """
    # Get distance
    distance = crud.get_distance(db, request.entry_gate_id, request.exit_gate_id)
    
    if not distance:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No route found between gates {request.entry_gate_id} and {request.exit_gate_id}"
        )
    
    # Get toll rate
    toll_rate = crud.get_toll_rate(db, request.vehicle_type)
    
    if toll_rate:
        rate_per_km = toll_rate.rate_per_km
        if toll_rate.flat_rate:
            fare_amount = toll_rate.flat_rate
        else:
            fare_amount = distance.distance_km * rate_per_km
    else:
        # Use default rates
        from app.config import settings
        rate_map = {
            VehicleType.MOTORBIKE: settings.motorbike_rate_per_km,
            VehicleType.CAR: settings.car_rate_per_km,
            VehicleType.TRUCK: settings.truck_rate_per_km,
            VehicleType.BUS: settings.truck_rate_per_km,
            VehicleType.UNKNOWN: settings.default_rate_per_km,
        }
        rate_per_km = rate_map.get(request.vehicle_type, settings.default_rate_per_km)
        fare_amount = distance.distance_km * rate_per_km
    
    return TollCalculationResponse(
        entry_gate_id=request.entry_gate_id,
        exit_gate_id=request.exit_gate_id,
        distance_km=distance.distance_km,
        vehicle_type=request.vehicle_type,
        rate_per_km=rate_per_km,
        fare_amount=fare_amount
    )


@router.get("/summary/daily", response_model=DailySummary)
def get_daily_summary(
    date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format"),
    db: Session = Depends(get_database)
):
    """
    Get daily toll summary statistics.
    """
    if date:
        target_date = datetime.strptime(date, "%Y-%m-%d")
    else:
        target_date = datetime.utcnow()
    
    start_date = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
    end_date = start_date + timedelta(days=1)
    
    # Get trips in date range
    trips = crud.get_trips_by_date_range(db, start_date, end_date)
    
    total_trips = len(trips)
    open_trips = sum(1 for t in trips if t.status == TripStatus.OPEN)
    closed_trips = sum(1 for t in trips if t.status == TripStatus.CLOSED)
    total_revenue = sum(t.fare_amount or 0 for t in trips)
    
    # Count unique vehicles
    unique_plates = set(t.plate_text for t in trips)
    vehicles_count = len(unique_plates)
    
    return DailySummary(
        date=start_date.strftime("%Y-%m-%d"),
        total_trips=total_trips,
        total_revenue=total_revenue,
        open_trips=open_trips,
        closed_trips=closed_trips,
        vehicles_count=vehicles_count
    )


@router.get("/summary/gates", response_model=List[GateSummary])
def get_gate_summary(db: Session = Depends(get_database)):
    """
    Get activity summary for all gates.
    """
    gates = crud.get_all_gates(db)
    summaries = []
    
    for gate in gates:
        # Count entries (trips starting at this gate)
        entry_count = db.query(crud.Trip).filter(
            crud.Trip.entry_gate_id == gate.id
        ).count()
        
        # Count exits (trips ending at this gate)
        exit_count = db.query(crud.Trip).filter(
            crud.Trip.exit_gate_id == gate.id
        ).count()
        
        # Count observations
        observation_count = db.query(crud.Observation).filter(
            crud.Observation.gate_id == gate.id
        ).count()
        
        summaries.append(GateSummary(
            gate_id=gate.id,
            gate_code=gate.code,
            gate_name=gate.name,
            entry_count=entry_count,
            exit_count=exit_count,
            total_observations=observation_count
        ))
    
    return summaries
