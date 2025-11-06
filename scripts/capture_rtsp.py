"""RTSP camera capture script for toll system.

This script captures frames from RTSP camera streams and publishes them
to Celery for processing.

Usage:
    python capture_rtsp.py --rtsp-url rtsp://camera_ip:port/stream --gate-code GATE_KA01
"""
import argparse
import time
import logging
import base64
import cv2
from datetime import datetime
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.anpr.worker import celery_app
from app.config import settings

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def capture_rtsp_stream(rtsp_url: str, gate_code: str, frame_skip: int = 5, max_retries: int = 3):
    """
    Capture frames from RTSP stream and send to Celery worker.
    
    Args:
        rtsp_url: RTSP camera URL
        gate_code: Gate code for this camera
        frame_skip: Process every Nth frame (default: 5)
        max_retries: Maximum connection retries
    """
    logger.info(f"Starting RTSP capture for {gate_code} from {rtsp_url}")
    
    retry_count = 0
    frame_count = 0
    
    while retry_count < max_retries:
        try:
            # Open video capture
            cap = cv2.VideoCapture(rtsp_url)
            
            if not cap.isOpened():
                logger.error(f"Failed to open RTSP stream: {rtsp_url}")
                retry_count += 1
                time.sleep(5)
                continue
            
            logger.info("RTSP stream opened successfully")
            retry_count = 0  # Reset on success
            
            while True:
                ret, frame = cap.read()
                
                if not ret:
                    logger.warning("Failed to read frame, reconnecting...")
                    break
                
                frame_count += 1
                
                # Skip frames based on frame_skip setting
                if frame_count % frame_skip != 0:
                    continue
                
                try:
                    # Encode frame as JPEG
                    _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
                    
                    # Convert to base64
                    frame_base64 = base64.b64encode(buffer).decode('utf-8')
                    
                    # Send to Celery
                    task = celery_app.send_task(
                        'process_frame',
                        args=[frame_base64, gate_code],
                        kwargs={'timestamp': datetime.utcnow().isoformat()}
                    )
                    
                    logger.info(f"Frame {frame_count} sent to worker (Task: {task.id})")
                
                except Exception as e:
                    logger.error(f"Error processing frame: {e}")
            
            cap.release()
        
        except Exception as e:
            logger.error(f"Error in capture loop: {e}")
            retry_count += 1
            time.sleep(5)
    
    logger.error(f"Max retries ({max_retries}) reached. Exiting.")


def capture_local_camera(camera_id: int, gate_code: str, frame_skip: int = 5):
    """
    Capture frames from local camera (for testing).
    
    Args:
        camera_id: Local camera ID (usually 0)
        gate_code: Gate code for this camera
        frame_skip: Process every Nth frame
    """
    logger.info(f"Starting local camera capture (ID: {camera_id}) for {gate_code}")
    
    cap = cv2.VideoCapture(camera_id)
    
    if not cap.isOpened():
        logger.error(f"Failed to open local camera {camera_id}")
        return
    
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            
            if not ret:
                logger.warning("Failed to read frame")
                break
            
            frame_count += 1
            
            # Skip frames
            if frame_count % frame_skip != 0:
                continue
            
            # Encode frame
            _, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 90])
            frame_base64 = base64.b64encode(buffer).decode('utf-8')
            
            # Send to Celery
            task = celery_app.send_task(
                'process_frame',
                args=[frame_base64, gate_code],
                kwargs={'timestamp': datetime.utcnow().isoformat()}
            )
            
            logger.info(f"Frame {frame_count} sent (Task: {task.id})")
            
            # Display frame (optional)
            cv2.imshow('Camera Feed', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        cap.release()
        cv2.destroyAllWindows()


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='RTSP Camera Capture for Toll System')
    parser.add_argument('--rtsp-url', type=str, help='RTSP stream URL')
    parser.add_argument('--camera-id', type=int, help='Local camera ID (for testing)')
    parser.add_argument('--gate-code', type=str, required=True, help='Gate code')
    parser.add_argument('--frame-skip', type=int, default=5, help='Process every Nth frame')
    parser.add_argument('--max-retries', type=int, default=3, help='Max connection retries')
    
    args = parser.parse_args()
    
    if args.rtsp_url:
        capture_rtsp_stream(
            args.rtsp_url,
            args.gate_code,
            args.frame_skip,
            args.max_retries
        )
    elif args.camera_id is not None:
        capture_local_camera(
            args.camera_id,
            args.gate_code,
            args.frame_skip
        )
    else:
        logger.error("Either --rtsp-url or --camera-id must be provided")
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
