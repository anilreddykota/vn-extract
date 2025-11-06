"""Test fare calculation logic."""
import pytest
from datetime import datetime, timedelta
from app.db import crud
from app.db.models import VehicleType
from app.anpr.worker import calculate_fare


class TestFareCalculation:
    """Test toll fare calculation."""
    
    def test_fare_with_toll_rate(self, db_session, sample_toll_rates):
        """Test fare calculation with configured rate."""
        # Calculate fare for car (2.5 per km)
        fare = calculate_fare(db_session, 150.0, VehicleType.CAR)
        expected = 150.0 * 2.5
        
        assert abs(fare - expected) < 0.01
    
    def test_fare_with_flat_rate(self, db_session):
        """Test fare calculation with flat rate."""
        # Create flat rate
        crud.create_toll_rate(
            db_session, "Flat Rate", VehicleType.MOTORBIKE, 0.0, 50.0
        )
        
        fare = calculate_fare(db_session, 100.0, VehicleType.MOTORBIKE)
        assert fare == 50.0
    
    def test_fare_without_toll_rate(self, db_session):
        """Test fare calculation with default rate (fallback)."""
        from app.config import settings
        
        # Calculate for unknown vehicle type (no configured rate)
        fare = calculate_fare(db_session, 100.0, VehicleType.UNKNOWN)
        expected = 100.0 * settings.default_rate_per_km
        
        assert abs(fare - expected) < 0.01
    
    def test_fare_different_vehicle_types(self, db_session, sample_toll_rates):
        """Test fare calculation for different vehicle types."""
        distance = 100.0
        
        # Car: 2.5 per km
        car_fare = calculate_fare(db_session, distance, VehicleType.CAR)
        assert abs(car_fare - 250.0) < 0.01
        
        # Truck: 5.0 per km
        truck_fare = calculate_fare(db_session, distance, VehicleType.TRUCK)
        assert abs(truck_fare - 500.0) < 0.01
        
        # Truck should be more expensive
        assert truck_fare > car_fare


class TestTripLogic:
    """Test complete trip logic."""
    
    def test_entry_creates_open_trip(self, db_session, sample_gates):
        """Test that detection at gate creates open trip."""
        gate1, _ = sample_gates
        plate = "KA01AB1234"
        
        # Create trip (entry)
        trip = crud.create_trip(
            db_session, plate, gate1.id, datetime.utcnow(), VehicleType.CAR
        )
        
        # Verify open trip exists
        open_trip = crud.get_open_trip(db_session, plate)
        assert open_trip is not None
        assert open_trip.id == trip.id
    
    def test_exit_closes_trip(self, db_session, sample_gates, sample_distance):
        """Test that detection at different gate closes trip."""
        gate1, gate2 = sample_gates
        plate = "KA01AB1234"
        
        # Entry
        entry_time = datetime.utcnow()
        trip = crud.create_trip(db_session, plate, gate1.id, entry_time, VehicleType.CAR)
        
        # Exit after 2 hours
        exit_time = entry_time + timedelta(hours=2)
        distance = 150.0
        fare = 375.0  # 150km * 2.5
        
        closed_trip = crud.close_trip(
            db_session, trip, gate2.id, exit_time, distance, fare
        )
        
        # Verify trip is closed
        assert closed_trip.status.value == "CLOSED"
        assert closed_trip.exit_gate_id == gate2.id
        assert closed_trip.fare_amount == fare
        
        # Verify no open trip exists
        open_trip = crud.get_open_trip(db_session, plate)
        assert open_trip is None
    
    def test_multiple_trips_same_vehicle(self, db_session, sample_gates):
        """Test multiple trips for same vehicle."""
        gate1, gate2 = sample_gates
        plate = "KA01AB1234"
        
        # First trip
        trip1 = crud.create_trip(db_session, plate, gate1.id, datetime.utcnow())
        crud.close_trip(
            db_session, trip1, gate2.id,
            datetime.utcnow() + timedelta(hours=2), 150.0, 375.0
        )
        
        # Second trip
        trip2 = crud.create_trip(db_session, plate, gate1.id, datetime.utcnow())
        
        # Get all trips
        trips = crud.get_trips_by_plate(db_session, plate)
        assert len(trips) == 2
        
        # Only one should be open
        open_trip = crud.get_open_trip(db_session, plate)
        assert open_trip.id == trip2.id


class TestEdgeCases:
    """Test edge cases and error conditions."""
    
    def test_zero_distance(self, db_session):
        """Test fare calculation with zero distance."""
        fare = calculate_fare(db_session, 0.0, VehicleType.CAR)
        assert fare == 0.0
    
    def test_large_distance(self, db_session, sample_toll_rates):
        """Test fare calculation with large distance."""
        fare = calculate_fare(db_session, 1000.0, VehicleType.CAR)
        expected = 1000.0 * 2.5
        assert abs(fare - expected) < 0.01
