"""CRUD operations for database entities."""
from typing import List, Optional, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from app.db.models import (
    Gate, Distance, TollRate, Vehicle, Observation, Trip, AuditLog,
    VehicleType, TripStatus
)


# ============= GATES =============

def create_gate(db: Session, code: str, name: str, latitude: Optional[float] = None, longitude: Optional[float] = None) -> Gate:
    """Create a new gate."""
    gate = Gate(code=code, name=name, latitude=latitude, longitude=longitude)
    db.add(gate)
    db.commit()
    db.refresh(gate)
    return gate


def get_gate_by_id(db: Session, gate_id: int) -> Optional[Gate]:
    """Get gate by ID."""
    return db.query(Gate).filter(Gate.id == gate_id).first()


def get_gate_by_code(db: Session, code: str) -> Optional[Gate]:
    """Get gate by code."""
    return db.query(Gate).filter(Gate.code == code).first()


def get_all_gates(db: Session) -> List[Gate]:
    """Get all gates."""
    return db.query(Gate).all()


# ============= DISTANCES =============

def create_distance(db: Session, gate_from_id: int, gate_to_id: int, distance_km: float) -> Distance:
    """Create distance between two gates."""
    distance = Distance(gate_from_id=gate_from_id, gate_to_id=gate_to_id, distance_km=distance_km)
    db.add(distance)
    db.commit()
    db.refresh(distance)
    return distance


def get_distance(db: Session, gate_from_id: int, gate_to_id: int) -> Optional[Distance]:
    """Get distance between two gates."""
    return db.query(Distance).filter(
        Distance.gate_from_id == gate_from_id,
        Distance.gate_to_id == gate_to_id
    ).first()


def get_all_distances(db: Session) -> List[Distance]:
    """Get all distances."""
    return db.query(Distance).all()


# ============= TOLL RATES =============

def create_toll_rate(db: Session, name: str, vehicle_type: VehicleType, rate_per_km: float, flat_rate: Optional[float] = None) -> TollRate:
    """Create a toll rate."""
    rate = TollRate(name=name, vehicle_type=vehicle_type, rate_per_km=rate_per_km, flat_rate=flat_rate)
    db.add(rate)
    db.commit()
    db.refresh(rate)
    return rate


def get_toll_rate(db: Session, vehicle_type: VehicleType) -> Optional[TollRate]:
    """Get toll rate for vehicle type."""
    return db.query(TollRate).filter(TollRate.vehicle_type == vehicle_type).first()


# ============= VEHICLES =============

def get_or_create_vehicle(db: Session, plate_text: str, vehicle_type: VehicleType = VehicleType.UNKNOWN) -> Vehicle:
    """Get existing vehicle or create new one."""
    vehicle = db.query(Vehicle).filter(Vehicle.plate_text == plate_text).first()
    if not vehicle:
        vehicle = Vehicle(plate_text=plate_text, vehicle_type=vehicle_type)
        db.add(vehicle)
        db.commit()
        db.refresh(vehicle)
    else:
        vehicle.last_seen_at = datetime.utcnow()
        db.commit()
    return vehicle


def get_vehicle_by_plate(db: Session, plate_text: str) -> Optional[Vehicle]:
    """Get vehicle by plate text."""
    return db.query(Vehicle).filter(Vehicle.plate_text == plate_text).first()


# ============= OBSERVATIONS =============

def create_observation(
    db: Session,
    plate_text: str,
    gate_id: int,
    confidence: float,
    bbox_json: Optional[str] = None,
    image_path: Optional[str] = None,
    observed_at: Optional[datetime] = None
) -> Observation:
    """Create a new observation."""
    vehicle = get_or_create_vehicle(db, plate_text)
    
    observation = Observation(
        plate_text=plate_text,
        gate_id=gate_id,
        vehicle_id=vehicle.id,
        confidence=confidence,
        bbox_json=bbox_json,
        image_path=image_path,
        observed_at=observed_at or datetime.utcnow()
    )
    db.add(observation)
    db.commit()
    db.refresh(observation)
    return observation


def get_recent_observations(db: Session, plate_text: str, gate_id: int, minutes: int = 5) -> List[Observation]:
    """Get recent observations for a plate at a gate."""
    cutoff = datetime.utcnow() - timedelta(minutes=minutes)
    return db.query(Observation).filter(
        Observation.plate_text == plate_text,
        Observation.gate_id == gate_id,
        Observation.observed_at >= cutoff
    ).all()


def get_latest_observation(db: Session, plate_text: str) -> Optional[Observation]:
    """Get the latest observation for a plate."""
    return db.query(Observation).filter(
        Observation.plate_text == plate_text
    ).order_by(desc(Observation.observed_at)).first()


# ============= TRIPS =============

def create_trip(
    db: Session,
    plate_text: str,
    entry_gate_id: int,
    entry_time: datetime,
    vehicle_type: VehicleType = VehicleType.UNKNOWN
) -> Trip:
    """Create a new trip."""
    vehicle = get_or_create_vehicle(db, plate_text, vehicle_type)
    
    trip = Trip(
        plate_text=plate_text,
        vehicle_id=vehicle.id,
        entry_gate_id=entry_gate_id,
        entry_time=entry_time,
        vehicle_type=vehicle_type,
        status=TripStatus.OPEN
    )
    db.add(trip)
    db.commit()
    db.refresh(trip)
    return trip


def get_open_trip(db: Session, plate_text: str) -> Optional[Trip]:
    """Get open trip for a plate."""
    return db.query(Trip).filter(
        Trip.plate_text == plate_text,
        Trip.status == TripStatus.OPEN
    ).first()


def close_trip(
    db: Session,
    trip: Trip,
    exit_gate_id: int,
    exit_time: datetime,
    distance_km: float,
    fare_amount: float
) -> Trip:
    """Close an open trip."""
    trip.exit_gate_id = exit_gate_id
    trip.exit_time = exit_time
    trip.distance_km = distance_km
    trip.fare_amount = fare_amount
    trip.status = TripStatus.CLOSED
    db.commit()
    db.refresh(trip)
    return trip


def get_trips_by_plate(db: Session, plate_text: str, limit: int = 100) -> List[Trip]:
    """Get trips for a plate."""
    return db.query(Trip).filter(
        Trip.plate_text == plate_text
    ).order_by(desc(Trip.entry_time)).limit(limit).all()


def get_trips_by_status(db: Session, status: TripStatus, limit: int = 100) -> List[Trip]:
    """Get trips by status."""
    return db.query(Trip).filter(
        Trip.status == status
    ).order_by(desc(Trip.entry_time)).limit(limit).all()


def get_trips_by_date_range(db: Session, start_date: datetime, end_date: datetime) -> List[Trip]:
    """Get trips within date range."""
    return db.query(Trip).filter(
        Trip.entry_time >= start_date,
        Trip.entry_time <= end_date
    ).order_by(desc(Trip.entry_time)).all()


# ============= AUDIT LOGS =============

def create_audit_log(
    db: Session,
    event_type: str,
    entity_type: Optional[str] = None,
    entity_id: Optional[int] = None,
    description: Optional[str] = None,
    metadata_json: Optional[str] = None
) -> AuditLog:
    """Create an audit log entry."""
    log = AuditLog(
        event_type=event_type,
        entity_type=entity_type,
        entity_id=entity_id,
        description=description,
        metadata_json=metadata_json
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log
