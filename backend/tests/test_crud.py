"""Test database CRUD operations."""
import pytest
from datetime import datetime, timedelta
from app.db import crud
from app.db.models import VehicleType, TripStatus


class TestGateCRUD:
    """Test gate CRUD operations."""
    
    def test_create_gate(self, db_session):
        """Test creating a gate."""
        gate = crud.create_gate(db_session, "TEST01", "Test Gate", 12.0, 77.0)
        
        assert gate.id is not None
        assert gate.code == "TEST01"
        assert gate.name == "Test Gate"
        assert gate.latitude == 12.0
        assert gate.longitude == 77.0
    
    def test_get_gate_by_code(self, db_session, sample_gates):
        """Test getting gate by code."""
        gate1, gate2 = sample_gates
        
        found = crud.get_gate_by_code(db_session, "GATE_TEST1")
        assert found is not None
        assert found.id == gate1.id
    
    def test_get_all_gates(self, db_session, sample_gates):
        """Test getting all gates."""
        gates = crud.get_all_gates(db_session)
        assert len(gates) == 2


class TestDistanceCRUD:
    """Test distance CRUD operations."""
    
    def test_create_distance(self, db_session, sample_gates):
        """Test creating distance."""
        gate1, gate2 = sample_gates
        
        distance = crud.create_distance(db_session, gate1.id, gate2.id, 150.0)
        
        assert distance.id is not None
        assert distance.gate_from_id == gate1.id
        assert distance.gate_to_id == gate2.id
        assert distance.distance_km == 150.0
    
    def test_get_distance(self, db_session, sample_gates, sample_distance):
        """Test getting distance between gates."""
        gate1, gate2 = sample_gates
        
        distance = crud.get_distance(db_session, gate1.id, gate2.id)
        assert distance is not None
        assert distance.distance_km == 150.0


class TestVehicleCRUD:
    """Test vehicle CRUD operations."""
    
    def test_get_or_create_vehicle_new(self, db_session):
        """Test creating new vehicle."""
        vehicle = crud.get_or_create_vehicle(db_session, "KA01AB1234", VehicleType.CAR)
        
        assert vehicle.id is not None
        assert vehicle.plate_text == "KA01AB1234"
        assert vehicle.vehicle_type == VehicleType.CAR
    
    def test_get_or_create_vehicle_existing(self, db_session):
        """Test getting existing vehicle."""
        # Create first
        vehicle1 = crud.get_or_create_vehicle(db_session, "KA01AB1234", VehicleType.CAR)
        
        # Get same vehicle
        vehicle2 = crud.get_or_create_vehicle(db_session, "KA01AB1234")
        
        assert vehicle1.id == vehicle2.id
    
    def test_get_vehicle_by_plate(self, db_session):
        """Test getting vehicle by plate."""
        crud.get_or_create_vehicle(db_session, "TEST1234", VehicleType.CAR)
        
        vehicle = crud.get_vehicle_by_plate(db_session, "TEST1234")
        assert vehicle is not None
        assert vehicle.plate_text == "TEST1234"


class TestObservationCRUD:
    """Test observation CRUD operations."""
    
    def test_create_observation(self, db_session, sample_gates):
        """Test creating observation."""
        gate1, _ = sample_gates
        
        observation = crud.create_observation(
            db_session,
            plate_text="KA01AB1234",
            gate_id=gate1.id,
            confidence=0.95,
            bbox_json='{"x1": 100, "y1": 200, "x2": 300, "y2": 400}'
        )
        
        assert observation.id is not None
        assert observation.plate_text == "KA01AB1234"
        assert observation.confidence == 0.95
    
    def test_get_recent_observations(self, db_session, sample_gates):
        """Test getting recent observations."""
        gate1, _ = sample_gates
        
        # Create observation
        crud.create_observation(db_session, "TEST1234", gate1.id, 0.9)
        
        # Get recent
        recent = crud.get_recent_observations(db_session, "TEST1234", gate1.id, minutes=5)
        assert len(recent) == 1


class TestTripCRUD:
    """Test trip CRUD operations."""
    
    def test_create_trip(self, db_session, sample_gates):
        """Test creating trip."""
        gate1, _ = sample_gates
        entry_time = datetime.utcnow()
        
        trip = crud.create_trip(
            db_session,
            plate_text="KA01AB1234",
            entry_gate_id=gate1.id,
            entry_time=entry_time,
            vehicle_type=VehicleType.CAR
        )
        
        assert trip.id is not None
        assert trip.plate_text == "KA01AB1234"
        assert trip.status == TripStatus.OPEN
    
    def test_get_open_trip(self, db_session, sample_gates):
        """Test getting open trip."""
        gate1, _ = sample_gates
        
        # Create open trip
        trip = crud.create_trip(
            db_session, "TEST1234", gate1.id, datetime.utcnow()
        )
        
        # Get open trip
        open_trip = crud.get_open_trip(db_session, "TEST1234")
        assert open_trip is not None
        assert open_trip.id == trip.id
    
    def test_close_trip(self, db_session, sample_gates, sample_distance):
        """Test closing trip."""
        gate1, gate2 = sample_gates
        
        # Create trip
        trip = crud.create_trip(
            db_session, "TEST1234", gate1.id, datetime.utcnow()
        )
        
        # Close trip
        exit_time = datetime.utcnow() + timedelta(hours=2)
        closed_trip = crud.close_trip(
            db_session,
            trip,
            exit_gate_id=gate2.id,
            exit_time=exit_time,
            distance_km=150.0,
            fare_amount=375.0
        )
        
        assert closed_trip.status == TripStatus.CLOSED
        assert closed_trip.exit_gate_id == gate2.id
        assert closed_trip.fare_amount == 375.0
    
    def test_get_trips_by_plate(self, db_session, sample_gates):
        """Test getting trips by plate."""
        gate1, _ = sample_gates
        
        # Create multiple trips
        crud.create_trip(db_session, "TEST1234", gate1.id, datetime.utcnow())
        crud.create_trip(db_session, "TEST1234", gate1.id, datetime.utcnow())
        
        trips = crud.get_trips_by_plate(db_session, "TEST1234")
        assert len(trips) == 2


class TestTollRateCRUD:
    """Test toll rate operations."""
    
    def test_create_toll_rate(self, db_session):
        """Test creating toll rate."""
        rate = crud.create_toll_rate(
            db_session, "Car Rate", VehicleType.CAR, 2.5, None
        )
        
        assert rate.id is not None
        assert rate.vehicle_type == VehicleType.CAR
        assert rate.rate_per_km == 2.5
    
    def test_get_toll_rate(self, db_session, sample_toll_rates):
        """Test getting toll rate."""
        rate = crud.get_toll_rate(db_session, VehicleType.CAR)
        assert rate is not None
        assert rate.rate_per_km == 2.5
