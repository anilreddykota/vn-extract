"""YOLOv8 + EasyOCR detector for ANPR."""
import os
import logging
from typing import List, Tuple, Optional
import numpy as np
import cv2
from ultralytics import YOLO
import easyocr
from app.config import settings
from app.anpr.utils import (
    normalize_plate_text,
    validate_indian_plate,
    calculate_confidence_score,
    preprocess_plate_roi
)

logger = logging.getLogger(__name__)


class ANPRDetector:
    """
    Automatic Number Plate Recognition detector using YOLOv8 and EasyOCR.
    """
    
    def __init__(self, model_path: Optional[str] = None, use_gpu: bool = False):
        """
        Initialize ANPR detector.
        
        Args:
            model_path: Path to YOLO model (default from settings)
            use_gpu: Whether to use GPU for inference
        """
        self.model_path = model_path or settings.yolo_model_path
        self.yolo_threshold = settings.yolo_confidence_threshold
        self.ocr_threshold = settings.ocr_confidence_threshold
        self.use_gpu = use_gpu
        
        # Initialize YOLO model
        logger.info(f"Loading YOLO model from {self.model_path}")
        try:
            self.yolo_model = YOLO(self.model_path)
            logger.info("YOLO model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            raise
        
        # Initialize EasyOCR reader
        logger.info(f"Initializing EasyOCR reader (GPU: {use_gpu})")
        try:
            self.ocr_reader = easyocr.Reader(['en'], gpu=use_gpu)
            logger.info("EasyOCR reader initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize EasyOCR: {e}")
            raise
    
    def detect_plates(self, frame: np.ndarray) -> List[Tuple[str, float, List[float]]]:
        """
        Detect number plates in a frame.
        
        Args:
            frame: Input frame as numpy array (BGR format)
            
        Returns:
            List of tuples (plate_text, confidence, bbox)
            where bbox is [x1, y1, x2, y2]
        """
        results = []
        
        try:
            # Run YOLO detection
            logger.info(f"Running YOLO detection on frame {frame.shape} with confidence threshold {self.yolo_threshold}")
            yolo_results = self.yolo_model(frame, conf=self.yolo_threshold, verbose=False)
            
            if not yolo_results or len(yolo_results) == 0:
                logger.info("No YOLO results returned")
                return results
            
            logger.info(f"YOLO returned {len(yolo_results)} results")
            
            # Process each detection
            for result in yolo_results:
                if result.boxes is None or len(result.boxes) == 0:
                    continue
                
                for box in result.boxes:
                    # Get bounding box coordinates
                    xyxy = box.xyxy[0].cpu().numpy()
                    x1, y1, x2, y2 = map(int, xyxy)
                    yolo_conf = float(box.conf[0])
                    
                    # Crop plate region
                    plate_roi = frame[y1:y2, x1:x2]
                    
                    if plate_roi.size == 0:
                        continue
                    
                    # Preprocess ROI
                    preprocessed_roi = preprocess_plate_roi(plate_roi)
                    
                    # Run OCR
                    ocr_results = self.ocr_reader.readtext(preprocessed_roi)
                    
                    if not ocr_results:
                        # Try on original ROI if preprocessed fails
                        ocr_results = self.ocr_reader.readtext(plate_roi)
                    
                    if not ocr_results:
                        continue
                    
                    # Get text with highest confidence
                    best_result = max(ocr_results, key=lambda x: x[2])
                    raw_text = best_result[1]
                    ocr_conf = best_result[2]
                    
                    # Normalize text
                    plate_text = normalize_plate_text(raw_text)
                    
                    # Validate format
                    if not validate_indian_plate(plate_text):
                        logger.debug(f"Invalid plate format: {plate_text} (raw: {raw_text})")
                        continue
                    
                    # Check confidence threshold
                    combined_conf = calculate_confidence_score(yolo_conf, ocr_conf)
                    
                    if combined_conf < self.ocr_threshold:
                        logger.debug(f"Low confidence: {combined_conf:.2f} for plate {plate_text}")
                        continue
                    
                    # Add to results
                    bbox = [float(x1), float(y1), float(x2), float(y2)]
                    results.append((plate_text, combined_conf, bbox))
                    
                    logger.info(f"Detected plate: {plate_text} (conf: {combined_conf:.2f})")
        
        except Exception as e:
            logger.error(f"Error during plate detection: {e}", exc_info=True)
        
        return results
    
    def detect_from_image_path(self, image_path: str) -> List[Tuple[str, float, List[float]]]:
        """
        Detect plates from image file path.
        
        Args:
            image_path: Path to image file
            
        Returns:
            List of tuples (plate_text, confidence, bbox)
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
        
        frame = cv2.imread(image_path)
        if frame is None:
            raise ValueError(f"Failed to load image: {image_path}")
        
        return self.detect_plates(frame)
    
    def detect_from_base64(self, base64_str: str) -> List[Tuple[str, float, List[float]]]:
        """
        Detect plates from base64 encoded image.
        
        Args:
            base64_str: Base64 encoded image string
            
        Returns:
            List of tuples (plate_text, confidence, bbox)
        """
        import base64
        
        # Decode base64
        img_data = base64.b64decode(base64_str)
        nparr = np.frombuffer(img_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            raise ValueError("Failed to decode base64 image")
        
        return self.detect_plates(frame)


# Global detector instance (singleton)
_detector_instance: Optional[ANPRDetector] = None


def get_detector() -> ANPRDetector:
    """
    Get or create global detector instance.
    
    Returns:
        ANPRDetector instance
    """
    global _detector_instance
    
    if _detector_instance is None:
        _detector_instance = ANPRDetector()
    
    return _detector_instance
