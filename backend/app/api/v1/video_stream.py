"""Video streaming endpoints with ANPR detection overlay."""
import cv2
import logging
import asyncio
import threading
from typing import Optional, Generator
from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.deps import get_database
from app.db import crud
from app.anpr.detector import get_detector
import numpy as np
import time

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/video", tags=["video"])

# Global variables for camera stream
camera_stream = None
camera_lock = threading.Lock()
stream_active = False

class CameraStream:
    """Camera stream with ANPR detection overlay."""
    
    def __init__(self, camera_id: int = 0, gate_code: str = "GATE_KA01"):
        self.camera_id = camera_id
        self.gate_code = gate_code
        self.cap = None
        self.detector = None
        self.is_running = False
        
    def start(self):
        """Start the camera stream."""
        try:
            logger.info(f"Starting camera {self.camera_id}...")
            
            # Simple camera initialization
            self.cap = cv2.VideoCapture(self.camera_id)
            
            if self.cap.isOpened():
                # Set basic properties
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                self.cap.set(cv2.CAP_PROP_FPS, 15)
                self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                
                # Test if we can read a frame
                ret, frame = self.cap.read()
                if ret and frame is not None:
                    logger.info(f"Camera {self.camera_id} initialized successfully")
                else:
                    logger.warning(f"Camera {self.camera_id} opened but cannot read frames")
                    self.cap.release()
                    self.cap = None
            else:
                logger.warning(f"Could not open camera {self.camera_id}")
                self.cap = None
            
            # Initialize detector
            self.detector = get_detector()
            self.is_running = True
            
            return True
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to start camera stream: {e}")
            # Still allow demo mode even if camera fails
            self.detector = get_detector()
            self.is_running = True
            return True
    
    def stop(self):
        """Stop the camera stream."""
        self.is_running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        logger.info("Camera stream stopped")
    
    def get_frame_with_detections(self) -> Optional[bytes]:
        """Get a frame with ANPR detections overlaid."""
        if not self.is_running:
            return None
        
        frame = None
        
        # Try to read from camera if available
        if self.cap and self.cap.isOpened():
            try:
                ret, frame = self.cap.read()
                if not ret or frame is None:
                    logger.debug("Failed to read frame from camera")
                    frame = None
            except Exception as e:
                logger.debug(f"Camera read error: {e}")
                frame = None
        
        # If no camera frame, create a simple demo frame
        if frame is None:
            frame = self._create_simple_frame()
        
        try:
            # Perform ANPR detection
            detections = self.detector.detect_plates(frame)
            
            # Draw detection overlays
            for detection in detections:
                bbox = detection.get('bbox', [])
                plate_text = detection.get('plate_text', '')
                confidence = detection.get('confidence', 0.0)
                
                if len(bbox) == 4 and confidence > 0.3:
                    x1, y1, x2, y2 = map(int, bbox)
                    
                    # Draw bounding box
                    color = (0, 255, 0) if confidence > 0.7 else (0, 255, 255)
                    cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                    
                    # Draw plate text and confidence
                    if plate_text:
                        label = f"{plate_text} ({confidence:.1%})"
                        font = cv2.FONT_HERSHEY_SIMPLEX
                        font_scale = 0.7
                        font_thickness = 2
                        
                        # Get text size for background
                        (text_width, text_height), _ = cv2.getTextSize(label, font, font_scale, font_thickness)
                        
                        # Draw background rectangle for text
                        cv2.rectangle(frame, (x1, y1 - text_height - 10), (x1 + text_width, y1), (0, 0, 0), -1)
                        
                        # Draw text
                        cv2.putText(frame, label, (x1, y1 - 5), font, font_scale, (255, 255, 255), font_thickness)
            
            # Add system info overlay
            info_text = f"Gate: {self.gate_code} | Detections: {len(detections)}"
            cv2.putText(frame, info_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.putText(frame, time.strftime("%Y-%m-%d %H:%M:%S"), (10, frame.shape[0] - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            
            # Encode frame to JPEG
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            return buffer.tobytes()
            
        except Exception as e:
            logger.error(f"Error processing frame: {e}")
            # Return raw frame if detection fails
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            return buffer.tobytes()
    
    def _create_error_frame(self) -> bytes:
        """Create an error frame when camera is not available."""
        # Create a simple error image
        error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Add error text
        font = cv2.FONT_HERSHEY_SIMPLEX
        text1 = "Camera Not Available"
        text2 = f"Gate: {self.gate_code}"
        text3 = "Using image upload mode instead"
        
        # Center the text
        cv2.putText(error_frame, text1, (160, 200), font, 1, (0, 0, 255), 2)
        cv2.putText(error_frame, text2, (250, 240), font, 0.8, (255, 255, 255), 2)
        cv2.putText(error_frame, text3, (150, 280), font, 0.6, (255, 255, 0), 2)
        
        # Add timestamp
        cv2.putText(error_frame, time.strftime("%Y-%m-%d %H:%M:%S"), 
                   (10, error_frame.shape[0] - 10), font, 0.5, (255, 255, 255), 1)
        
        # Encode to JPEG
        _, buffer = cv2.imencode('.jpg', error_frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        return buffer.tobytes()
    
    def _create_demo_frame(self) -> bytes:
        """Create a demo frame that simulates a live camera feed."""
        # Create a realistic-looking road scene
        demo_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Create a road-like background (gray asphalt)
        demo_frame[:] = (50, 50, 50)
        
        # Add road markings (white lines)
        cv2.line(demo_frame, (0, 240), (640, 240), (255, 255, 255), 3)  # Center line
        cv2.line(demo_frame, (0, 180), (640, 180), (255, 255, 255), 2)  # Lane marker
        cv2.line(demo_frame, (0, 300), (640, 300), (255, 255, 255), 2)  # Lane marker
        
        # Add some moving elements to simulate traffic
        current_time = time.time()
        
        # Simulate a moving vehicle (rectangle)
        car_x = int((current_time * 50) % 700) - 50  # Moving car
        if 0 <= car_x <= 590:
            # Car body (blue)
            cv2.rectangle(demo_frame, (car_x, 200), (car_x + 100, 260), (200, 100, 50), -1)
            # Car windows (light blue)
            cv2.rectangle(demo_frame, (car_x + 10, 210), (car_x + 90, 240), (255, 200, 150), -1)
            
            # Simulate license plate on the car
            plate_x = car_x + 30
            plate_y = 250
            cv2.rectangle(demo_frame, (plate_x, plate_y), (plate_x + 40, plate_y + 15), (255, 255, 255), -1)
            cv2.rectangle(demo_frame, (plate_x, plate_y), (plate_x + 40, plate_y + 15), (0, 0, 0), 1)
            
            # Add demo plate text
            cv2.putText(demo_frame, "KA01AB1234", (plate_x + 2, plate_y + 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.25, (0, 0, 0), 1)
            
            # Add detection box around the license plate
            cv2.rectangle(demo_frame, (plate_x - 5, plate_y - 5), (plate_x + 45, plate_y + 20), (0, 255, 0), 2)
            
            # Add detection label
            cv2.putText(demo_frame, "KA01AB1234 (85%)", (plate_x - 5, plate_y - 8), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        
        # Add system info overlay
        info_text = f"Gate: {self.gate_code} | DEMO MODE | Detections: 1"
        cv2.putText(demo_frame, info_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        # Add timestamp
        cv2.putText(demo_frame, time.strftime("%Y-%m-%d %H:%M:%S"), (10, demo_frame.shape[0] - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Add "LIVE" indicator with blinking effect
        if int(current_time * 2) % 2:  # Blink every 0.5 seconds
            cv2.circle(demo_frame, (600, 40), 8, (0, 0, 255), -1)
            cv2.putText(demo_frame, "LIVE", (570, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
        # Encode to JPEG
        _, buffer = cv2.imencode('.jpg', demo_frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        return buffer.tobytes()
    
    def _create_simple_frame(self) -> np.ndarray:
        """Create a simple frame when camera is not available."""
        # Create a simple gray frame
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        frame[:] = (64, 64, 64)  # Dark gray background
        
        # Add simple text
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(frame, "Camera Feed", (200, 200), font, 1.5, (255, 255, 255), 2)
        cv2.putText(frame, f"Gate: {self.gate_code}", (220, 250), font, 1, (255, 255, 255), 2)
        cv2.putText(frame, "Waiting for camera...", (180, 300), font, 0.8, (200, 200, 200), 1)
        
        # Add timestamp
        cv2.putText(frame, time.strftime("%Y-%m-%d %H:%M:%S"), 
                   (10, frame.shape[0] - 10), font, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def _list_available_cameras(self):
        """List all available cameras on the system."""
        logger.info("🔍 Scanning for available cameras...")
        available_cameras = []
        
        for i in range(5):  # Check cameras 0-4
            try:
                cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
                if cap.isOpened():
                    ret, frame = cap.read()
                    if ret and frame is not None:
                        available_cameras.append(i)
                        logger.info(f"📷 Found working camera at index {i}")
                cap.release()
            except Exception as e:
                continue
        
        if available_cameras:
            logger.info(f"✅ Available cameras: {available_cameras}")
        else:
            logger.warning("❌ No cameras detected on the system")
    


def generate_video_stream(camera_id: int = 0, gate_code: str = "GATE_KA01") -> Generator[bytes, None, None]:
    """Generate video stream with simple 1-second polling."""
    global camera_stream, stream_active
    
    with camera_lock:
        if camera_stream is None:
            camera_stream = CameraStream(camera_id, gate_code)
            camera_stream.start()
        stream_active = True
    
    try:
        while stream_active and camera_stream.is_running:
            frame_bytes = camera_stream.get_frame_with_detections()
            if frame_bytes:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            
            # Poll every 1 second as requested
            time.sleep(1.0)
            
    except Exception as e:
        logger.error(f"Error in video stream: {e}")
    finally:
        with camera_lock:
            stream_active = False

@router.get("/stream")
async def video_stream_endpoint(
    camera_id: int = Query(default=0, description="Camera ID (usually 0 for default camera)"),
    gate_code: str = Query(default="GATE_KA01", description="Gate code for this camera"),
    db: Session = Depends(get_database)
):
    """
    Live video stream with ANPR detection overlay.
    
    Returns MJPEG stream that can be displayed in HTML video tag or img tag.
    """
    # Validate gate exists
    gate = crud.get_gate_by_code(db, gate_code)
    if not gate:
        raise HTTPException(status_code=404, detail=f"Gate '{gate_code}' not found")
    
    return StreamingResponse(
        generate_video_stream(camera_id, gate_code),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

@router.post("/stream/stop")
async def stop_video_stream():
    """Stop the active video stream."""
    global camera_stream, stream_active
    
    with camera_lock:
        stream_active = False
        if camera_stream:
            camera_stream.stop()
            camera_stream = None
    
    return {"message": "Video stream stopped"}

@router.get("/stream/status")
async def get_stream_status():
    """Get current video stream status."""
    global camera_stream, stream_active
    
    # Check if any cameras are available
    camera_available = False
    try:
        test_cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if test_cap.isOpened():
            ret, frame = test_cap.read()
            camera_available = ret and frame is not None
        test_cap.release()
    except Exception:
        camera_available = False
    
    return {
        "active": stream_active,
        "camera_available": camera_available,
        "current_stream_running": camera_stream is not None and camera_stream.is_running if camera_stream else False
    }

@router.get("/test_feed")
async def test_video_feed():
    """
    Test video feed that works without camera - shows a demo frame.
    Useful for testing when no camera is available.
    """
    def generate_test_frame():
        # Create a test frame
        test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Create a gradient background
        for i in range(480):
            for j in range(640):
                test_frame[i, j] = [i % 255, j % 255, (i + j) % 255]
        
        # Add some text
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(test_frame, "ANPR Test Feed", (200, 100), font, 1, (255, 255, 255), 2)
        cv2.putText(test_frame, "Upload images using the file upload", (120, 150), font, 0.6, (255, 255, 255), 2)
        cv2.putText(test_frame, "feature for plate detection", (150, 180), font, 0.6, (255, 255, 255), 2)
        
        # Simulate detection box
        cv2.rectangle(test_frame, (200, 220), (440, 280), (0, 255, 0), 2)
        cv2.putText(test_frame, "KA01AB1234 (95%)", (205, 245), font, 0.7, (255, 255, 255), 2)
        
        # Add timestamp
        cv2.putText(test_frame, time.strftime("%Y-%m-%d %H:%M:%S"), 
                   (10, test_frame.shape[0] - 10), font, 0.5, (255, 255, 255), 1)
        
        # Encode frame to JPEG
        _, buffer = cv2.imencode('.jpg', test_frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
        return buffer.tobytes()
    
    return StreamingResponse(
        iter([b'--frame\r\nContent-Type: image/jpeg\r\n\r\n' + generate_test_frame() + b'\r\n']),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

