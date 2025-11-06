"""Utility functions for ANPR processing."""
import re
from typing import Optional
from datetime import datetime, timedelta
from app.config import settings


# Local cache for deduplication (replacing Redis)
_detection_cache = {}


def normalize_plate_text(text: str) -> str:
    """
    Normalize plate text by removing special characters and applying corrections.
    
    Args:
        text: Raw OCR text
        
    Returns:
        Normalized plate text
    """
    # Convert to uppercase
    text = text.upper().strip()
    
    # Remove special characters except alphanumeric
    text = re.sub(r'[^A-Z0-9]', '', text)
    
    # Common OCR corrections (heuristic)
    # These can be fine-tuned based on actual OCR errors
    corrections = {
        'O': '0',  # Letter O to zero (context-dependent)
        'I': '1',  # Letter I to one (context-dependent)
        'S': '5',  # Letter S to five (context-dependent)
        'B': '8',  # Letter B to eight (context-dependent, low confidence)
    }
    
    # Apply corrections cautiously - only in digit positions
    # Indian format: 2 letters, 1-2 digits, 1-2 letters, 4 digits
    # Example: KA01AB1234
    
    return text


def validate_indian_plate(plate_text: str) -> bool:
    """
    Validate if plate text matches Indian number plate format.
    
    Common formats:
    - State code (2 letters) + District code (2 digits) + Series (1-2 letters) + Number (4 digits)
    - Example: KA01AB1234, DL12C5678, MH02AB1234
    
    Args:
        plate_text: Normalized plate text
        
    Returns:
        True if valid format
    """
    # Standard format: 2 letters + 2 digits + 1-2 letters + 4 digits
    pattern = r'^[A-Z]{2}\d{1,2}[A-Z]{1,2}\d{4}$'
    
    return bool(re.match(pattern, plate_text))


def is_duplicate_detection(plate_text: str, gate_code: str, seconds: int = None) -> bool:
    """
    Check if this detection is a duplicate (same plate at same gate recently).
    
    Uses local cache for fast deduplication.
    
    Args:
        plate_text: Normalized plate text
        gate_code: Gate code
        seconds: Deduplication window (default from settings)
        
    Returns:
        True if duplicate
    """
    if seconds is None:
        seconds = settings.dedupe_seconds
    
    key = f"detection:{plate_text}:{gate_code}"
    current_time = datetime.utcnow()
    
    # Clean expired entries from cache
    expired_keys = []
    for cache_key, timestamp in _detection_cache.items():
        if (current_time - timestamp).total_seconds() > seconds:
            expired_keys.append(cache_key)
    
    for expired_key in expired_keys:
        del _detection_cache[expired_key]
    
    # Check if key exists in cache
    if key in _detection_cache:
        return True
    
    # Set key with current timestamp
    _detection_cache[key] = current_time
    return False


def should_process_frame(frame_number: int) -> bool:
    """
    Determine if frame should be processed based on frame skip settings.
    
    Args:
        frame_number: Current frame number
        
    Returns:
        True if frame should be processed
    """
    return frame_number % settings.frame_skip == 0


def calculate_confidence_score(yolo_conf: float, ocr_conf: float) -> float:
    """
    Calculate combined confidence score from YOLO and OCR.
    
    Args:
        yolo_conf: YOLO detection confidence
        ocr_conf: OCR recognition confidence
        
    Returns:
        Combined confidence score (0-1)
    """
    # Weighted average: YOLO 40%, OCR 60%
    return (yolo_conf * 0.4) + (ocr_conf * 0.6)


def format_bbox(bbox: list) -> str:
    """
    Format bounding box as JSON string.
    
    Args:
        bbox: List of [x1, y1, x2, y2]
        
    Returns:
        JSON string
    """
    import json
    return json.dumps({
        "x1": float(bbox[0]),
        "y1": float(bbox[1]),
        "x2": float(bbox[2]),
        "y2": float(bbox[3])
    })


def parse_bbox(bbox_json: str) -> Optional[list]:
    """
    Parse bounding box from JSON string.
    
    Args:
        bbox_json: JSON string
        
    Returns:
        List of [x1, y1, x2, y2] or None
    """
    import json
    try:
        data = json.loads(bbox_json)
        return [data["x1"], data["y1"], data["x2"], data["y2"]]
    except:
        return None


def preprocess_plate_roi(image):
    """
    Preprocess plate region of interest for better OCR.
    
    Args:
        image: OpenCV image (BGR)
        
    Returns:
        Preprocessed image
    """
    import cv2
    
    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Apply bilateral filter to reduce noise while keeping edges
    denoised = cv2.bilateralFilter(gray, 11, 17, 17)
    
    # Apply adaptive thresholding
    thresh = cv2.adaptiveThreshold(
        denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
    )
    
    # Optional: Apply morphological operations to clean up
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    
    return cleaned


def get_vehicle_type_from_plate(plate_text: str) -> str:
    """
    Infer vehicle type from plate text (basic heuristic).
    
    In India, certain series indicate vehicle types.
    This is a placeholder for more sophisticated logic.
    
    Args:
        plate_text: Normalized plate text
        
    Returns:
        Vehicle type string
    """
    # This is a simplified heuristic
    # Real implementation would need more data
    
    # Commercial vehicles often have specific series
    if len(plate_text) >= 4:
        series = plate_text[2:4]
        if series.isdigit():
            district_code = int(series)
            # This is just an example - real logic would be more complex
            if district_code > 50:
                return "TRUCK"
    
    return "CAR"  # Default


def is_trip_time_valid(entry_time: datetime, exit_time: datetime, distance_km: float) -> bool:
    """
    Validate if trip time is reasonable given the distance.
    
    Prevents fraud where same plate is detected at distant gates too quickly.
    
    Args:
        entry_time: Entry timestamp
        exit_time: Exit timestamp
        distance_km: Distance between gates
        
    Returns:
        True if time is valid
    """
    # Calculate minimum travel time assuming max speed of 120 km/h
    min_travel_hours = distance_km / 120.0
    min_travel_time = timedelta(hours=min_travel_hours)
    
    # Calculate maximum travel time (24 hours from settings)
    max_travel_time = timedelta(hours=settings.trip_max_hours)
    
    actual_travel_time = exit_time - entry_time
    
    return min_travel_time <= actual_travel_time <= max_travel_time
