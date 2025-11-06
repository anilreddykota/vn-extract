"""Test ANPR utility functions."""
import pytest
from app.anpr.utils import (
    normalize_plate_text,
    validate_indian_plate,
    calculate_confidence_score,
    is_trip_time_valid,
    format_bbox,
    parse_bbox
)
from datetime import datetime, timedelta


class TestPlateNormalization:
    """Test plate text normalization."""
    
    def test_normalize_uppercase(self):
        """Test uppercase conversion."""
        assert normalize_plate_text("ka01ab1234") == "KA01AB1234"
    
    def test_normalize_remove_special_chars(self):
        """Test removal of special characters."""
        assert normalize_plate_text("KA-01-AB-1234") == "KA01AB1234"
        assert normalize_plate_text("KA 01 AB 1234") == "KA01AB1234"
    
    def test_normalize_strip_whitespace(self):
        """Test whitespace stripping."""
        assert normalize_plate_text("  KA01AB1234  ") == "KA01AB1234"


class TestPlateValidation:
    """Test Indian plate validation."""
    
    def test_valid_plates(self):
        """Test valid Indian plate formats."""
        assert validate_indian_plate("KA01AB1234") == True
        assert validate_indian_plate("DL12CD5678") == True
        assert validate_indian_plate("MH02X9012") == True
        assert validate_indian_plate("TN9AB1234") == True
    
    def test_invalid_plates(self):
        """Test invalid plate formats."""
        assert validate_indian_plate("KA01234") == False  # Too short
        assert validate_indian_plate("K01AB1234") == False  # Only 1 letter at start
        assert validate_indian_plate("KA01AB12") == False  # Only 2 digits at end
        assert validate_indian_plate("1234567890") == False  # All digits
        assert validate_indian_plate("ABCDEFGHIJ") == False  # All letters


class TestConfidenceCalculation:
    """Test confidence score calculation."""
    
    def test_confidence_score(self):
        """Test combined confidence calculation."""
        # YOLO 40%, OCR 60%
        score = calculate_confidence_score(0.9, 0.8)
        expected = (0.9 * 0.4) + (0.8 * 0.6)
        assert abs(score - expected) < 0.001
    
    def test_confidence_extremes(self):
        """Test confidence with extreme values."""
        assert calculate_confidence_score(1.0, 1.0) == 1.0
        assert calculate_confidence_score(0.0, 0.0) == 0.0


class TestBboxOperations:
    """Test bounding box operations."""
    
    def test_format_bbox(self):
        """Test bbox formatting to JSON."""
        bbox = [100.5, 200.3, 300.7, 400.9]
        json_str = format_bbox(bbox)
        
        assert '100.5' in json_str
        assert '200.3' in json_str
        assert '300.7' in json_str
        assert '400.9' in json_str
    
    def test_parse_bbox(self):
        """Test bbox parsing from JSON."""
        json_str = '{"x1": 100.5, "y1": 200.3, "x2": 300.7, "y2": 400.9}'
        bbox = parse_bbox(json_str)
        
        assert len(bbox) == 4
        assert abs(bbox[0] - 100.5) < 0.001
        assert abs(bbox[1] - 200.3) < 0.001
    
    def test_parse_invalid_bbox(self):
        """Test parsing invalid bbox JSON."""
        assert parse_bbox("invalid json") is None
        assert parse_bbox("{}") is None


class TestTripTimeValidation:
    """Test trip time validation."""
    
    def test_valid_trip_time(self):
        """Test valid trip times."""
        entry = datetime.utcnow()
        distance_km = 150.0
        
        # Valid: 2 hours for 150km (75 km/h average)
        exit_time = entry + timedelta(hours=2)
        assert is_trip_time_valid(entry, exit_time, distance_km) == True
    
    def test_too_fast_trip(self):
        """Test trip that's too fast (unrealistic)."""
        entry = datetime.utcnow()
        distance_km = 150.0
        
        # Too fast: 30 minutes for 150km (300 km/h)
        exit_time = entry + timedelta(minutes=30)
        assert is_trip_time_valid(entry, exit_time, distance_km) == False
    
    def test_too_slow_trip(self):
        """Test trip that's too slow (exceeds max time)."""
        entry = datetime.utcnow()
        distance_km = 150.0
        
        # Too slow: 30 hours (exceeds 24 hour max)
        exit_time = entry + timedelta(hours=30)
        assert is_trip_time_valid(entry, exit_time, distance_km) == False
    
    def test_edge_cases(self):
        """Test edge cases for trip time."""
        entry = datetime.utcnow()
        distance_km = 120.0
        
        # Exactly at max speed (120 km/h): 1 hour for 120km
        exit_time = entry + timedelta(hours=1)
        assert is_trip_time_valid(entry, exit_time, distance_km) == True
