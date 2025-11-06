"""SQLAlchemy ORM models for toll system."""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, DateTime, ForeignKey,
    Text, Enum as SQLEnum, Index, UniqueConstraint
)
from sqlalchemy.orm import relationship
import enum
from app.db.session import Base


class VehicleType(str, enum.Enum):
    """Vehicle type enumeration."""
    MOTORBIKE = "MOTORBIKE"
    CAR = "CAR"
    TRUCK = "TRUCK"
    BUS = "BUS"
    UNKNOWN = "UNKNOWN"


class TripStatus(str, enum.Enum):
    """Trip status enumeration."""
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    DISPUTED = "DISPUTED"


class Gate(Base):
    """Toll gate/plaza model."""
    __tablename__ = "gates"
    
    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(200), nullable=False)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    observations = relationship("Observation", back_populates="gate")
    entry_trips = relationship("Trip", foreign_keys="Trip.entry_gate_id", back_populates="entry_gate")
    exit_trips = relationship("Trip", foreign_keys="Trip.exit_gate_id", back_populates="exit_gate")
    distances_from = relationship("Distance", foreign_keys="Distance.gate_from_id", back_populates="from_gate")
    distances_to = relationship("Distance", foreign_keys="Distance.gate_to_id", back_populates="to_gate")


class Distance(Base):
    """Distance matrix between gates."""
    __tablename__ = "distances"
    
    id = Column(Integer, primary_key=True, index=True)
    gate_from_id = Column(Integer, ForeignKey("gates.id"), nullable=False)
    gate_to_id = Column(Integer, ForeignKey("gates.id"), nullable=False)
    distance_km = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    from_gate = relationship("Gate", foreign_keys=[gate_from_id], back_populates="distances_from")
    to_gate = relationship("Gate", foreign_keys=[gate_to_id], back_populates="distances_to")
    
    # Constraints
    __table_args__ = (
        UniqueConstraint('gate_from_id', 'gate_to_id', name='uq_gate_pair'),
        Index('idx_gate_from', 'gate_from_id'),
        Index('idx_gate_to', 'gate_to_id'),
    )


class TollRate(Base):
    """Toll rate configuration."""
    __tablename__ = "toll_rates"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    vehicle_type = Column(SQLEnum(VehicleType), nullable=False)
    rate_per_km = Column(Float, nullable=False)
    flat_rate = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Vehicle(Base):
    """Vehicle registry."""
    __tablename__ = "vehicles"
    
    id = Column(Integer, primary_key=True, index=True)
    plate_text = Column(String(20), unique=True, nullable=False, index=True)
    vehicle_type = Column(SQLEnum(VehicleType), default=VehicleType.UNKNOWN)
    first_seen_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_seen_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    observations = relationship("Observation", back_populates="vehicle")
    trips = relationship("Trip", back_populates="vehicle")


class Observation(Base):
    """Individual plate detection observation."""
    __tablename__ = "observations"
    
    id = Column(Integer, primary_key=True, index=True)
    plate_text = Column(String(20), nullable=False, index=True)
    gate_id = Column(Integer, ForeignKey("gates.id"), nullable=False)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)
    observed_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    confidence = Column(Float, nullable=False)
    bbox_json = Column(Text, nullable=True)  # JSON string of bounding box
    image_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    gate = relationship("Gate", back_populates="observations")
    vehicle = relationship("Vehicle", back_populates="observations")
    
    __table_args__ = (
        Index('idx_plate_gate_time', 'plate_text', 'gate_id', 'observed_at'),
    )


class Trip(Base):
    """Vehicle journey from entry to exit."""
    __tablename__ = "trips"
    
    id = Column(Integer, primary_key=True, index=True)
    plate_text = Column(String(20), nullable=False, index=True)
    vehicle_id = Column(Integer, ForeignKey("vehicles.id"), nullable=True)
    entry_gate_id = Column(Integer, ForeignKey("gates.id"), nullable=False)
    entry_time = Column(DateTime, nullable=False, index=True)
    exit_gate_id = Column(Integer, ForeignKey("gates.id"), nullable=True)
    exit_time = Column(DateTime, nullable=True)
    distance_km = Column(Float, nullable=True)
    fare_amount = Column(Float, nullable=True)
    vehicle_type = Column(SQLEnum(VehicleType), default=VehicleType.UNKNOWN)
    status = Column(SQLEnum(TripStatus), default=TripStatus.OPEN, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="trips")
    entry_gate = relationship("Gate", foreign_keys=[entry_gate_id], back_populates="entry_trips")
    exit_gate = relationship("Gate", foreign_keys=[exit_gate_id], back_populates="exit_trips")
    
    __table_args__ = (
        Index('idx_plate_status', 'plate_text', 'status'),
    )


class AuditLog(Base):
    """Audit trail for system events."""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    event_type = Column(String(50), nullable=False, index=True)
    entity_type = Column(String(50), nullable=True)
    entity_id = Column(Integer, nullable=True)
    description = Column(Text, nullable=True)
    metadata_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
