"""Pydantic schemas for API request/response."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, validator
from app.db.models import VehicleType, TripStatus


# ============= GATE SCHEMAS =============

class GateBase(BaseModel):
    """Base gate schema."""
    code: str = Field(..., min_length=1, max_length=50)
    name: str = Field(..., min_length=1, max_length=200)
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class GateCreate(GateBase):
    """Schema for creating a gate."""
    pass


class GateResponse(GateBase):
    """Schema for gate response."""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= DISTANCE SCHEMAS =============

class DistanceBase(BaseModel):
    """Base distance schema."""
    gate_from_id: int
    gate_to_id: int
    distance_km: float = Field(..., gt=0)


class DistanceCreate(DistanceBase):
    """Schema for creating distance."""
    pass


class DistanceResponse(DistanceBase):
    """Schema for distance response."""
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= TOLL RATE SCHEMAS =============

class TollRateBase(BaseModel):
    """Base toll rate schema."""
    name: str
    vehicle_type: VehicleType
    rate_per_km: float = Field(..., gt=0)
    flat_rate: Optional[float] = None


class TollRateCreate(TollRateBase):
    """Schema for creating toll rate."""
    pass


class TollRateResponse(TollRateBase):
    """Schema for toll rate response."""
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============= VEHICLE SCHEMAS =============

class VehicleBase(BaseModel):
    """Base vehicle schema."""
    plate_text: str = Field(..., min_length=1, max_length=20)
    vehicle_type: VehicleType = VehicleType.UNKNOWN


class VehicleResponse(VehicleBase):
    """Schema for vehicle response."""
    id: int
    first_seen_at: datetime
    last_seen_at: datetime
    
    class Config:
        from_attributes = True


# ============= OBSERVATION SCHEMAS =============

class ObservationBase(BaseModel):
    """Base observation schema."""
    plate_text: str
    gate_id: int
    confidence: float = Field(..., ge=0, le=1)
    bbox_json: Optional[str] = None
    image_path: Optional[str] = None


class ObservationCreate(ObservationBase):
    """Schema for creating observation."""
    observed_at: Optional[datetime] = None


class ObservationResponse(ObservationBase):
    """Schema for observation response."""
    id: int
    vehicle_id: Optional[int]
    observed_at: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True


# ============= TRIP SCHEMAS =============

class TripBase(BaseModel):
    """Base trip schema."""
    plate_text: str
    vehicle_type: VehicleType = VehicleType.UNKNOWN


class TripResponse(TripBase):
    """Schema for trip response."""
    id: int
    vehicle_id: Optional[int]
    entry_gate_id: int
    entry_time: datetime
    exit_gate_id: Optional[int]
    exit_time: Optional[datetime]
    distance_km: Optional[float]
    fare_amount: Optional[float]
    status: TripStatus
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ============= FRAME SCHEMAS =============

class FrameSubmit(BaseModel):
    """Schema for submitting a frame for processing."""
    gate_code: str = Field(..., description="Gate code where frame was captured")
    image_base64: Optional[str] = Field(None, description="Base64 encoded image")
    timestamp: Optional[datetime] = None


class FrameProcessResult(BaseModel):
    """Result of frame processing."""
    success: bool
    task_id: Optional[str] = None
    message: str
    detections: Optional[List[dict]] = None


# ============= DETECTION SCHEMAS =============

class DetectionResult(BaseModel):
    """Schema for detection result."""
    plate_text: str
    confidence: float
    bbox: List[float]
    gate_code: str
    timestamp: datetime
    observation_id: Optional[int] = None
    trip_id: Optional[int] = None
    trip_status: Optional[str] = None


# ============= TOLL CALCULATION SCHEMAS =============

class TollCalculationRequest(BaseModel):
    """Request for toll calculation."""
    entry_gate_id: int
    exit_gate_id: int
    vehicle_type: VehicleType = VehicleType.CAR


class TollCalculationResponse(BaseModel):
    """Response for toll calculation."""
    entry_gate_id: int
    exit_gate_id: int
    distance_km: float
    vehicle_type: VehicleType
    rate_per_km: float
    fare_amount: float


# ============= SUMMARY SCHEMAS =============

class DailySummary(BaseModel):
    """Daily toll summary."""
    date: str
    total_trips: int
    total_revenue: float
    open_trips: int
    closed_trips: int
    vehicles_count: int


class GateSummary(BaseModel):
    """Gate activity summary."""
    gate_id: int
    gate_code: str
    gate_name: str
    entry_count: int
    exit_count: int
    total_observations: int


# ============= LIVE EVENT SCHEMAS =============

class LiveEvent(BaseModel):
    """Schema for live detection events via Socket.IO."""
    event_type: str  # "detection", "trip_open", "trip_closed"
    timestamp: datetime
    plate_text: str
    gate_code: str
    confidence: Optional[float] = None
    fare_amount: Optional[float] = None
    distance_km: Optional[float] = None
