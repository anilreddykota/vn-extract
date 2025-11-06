"""Plate observation and detection endpoints."""
from typing import List, Optional
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.deps import get_database
from app.db import crud
from app.schemas import ObservationResponse, FrameSubmit, FrameProcessResult
import base64
import logging
import numpy as np
import cv2

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/plates", tags=["plates"])


@router.post("/detect", response_model=FrameProcessResult)
async def detect_from_frame(
    gate_code: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_database)
):
    """
    Upload a frame image for plate detection.
    
    The frame will be processed immediately and synchronously.
    """
    # Validate gate exists
    gate = crud.get_gate_by_code(db, gate_code)
    if not gate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Gate '{gate_code}' not found"
        )
    
    # Read file
    contents = await file.read()
    
    # Convert to base64
    image_base64 = base64.b64encode(contents).decode('utf-8')
    
    # Direct processing - no Celery needed
    try:
        from app.anpr.detector import get_detector
        
        # Decode image
        image_data = base64.b64decode(image_base64)
        nparr = np.frombuffer(image_data, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image format"
            )
        
        # Get detector and process immediately
        detector = get_detector()
        logger.info(f"Processing image for gate {gate_code}, image shape: {frame.shape}")
        
        detections = detector.detect_plates(frame)
        logger.info(f"Detection completed. Found {len(detections)} raw detections")
        
        # Log details of each detection
        for i, detection in enumerate(detections):
            logger.info(f"Detection {i+1}: {detection}")
        
        # Process detections and save to database
        observations = []
        detection_results = []
        
        for detection in detections:
            # detection is a tuple: (plate_text, confidence, bbox)
            plate_text, confidence, bbox = detection
            
            if plate_text and confidence > 0.5:
                # Create observation record
                observation = crud.create_observation(
                    db=db,
                    plate_text=plate_text,
                    gate_id=gate.id,
                    confidence=confidence,
                    bbox_json=str(bbox),
                    observed_at=datetime.utcnow()
                )
                observations.append(observation)
                
                # Add to detection results for API response
                detection_results.append({
                    "plate_text": plate_text,
                    "confidence": confidence,
                    "bbox": bbox,
                    "gate_code": gate_code,
                    "timestamp": datetime.utcnow().isoformat(),
                    "observation_id": observation.id
                })
                
                # Broadcast detection event via WebSocket
                from app.main import broadcast_detection_event
                
                event_data = {
                    "event_type": "ENTRY",
                    "plate_text": plate_text,
                    "gate_code": gate_code,
                    "confidence": confidence,
                    "timestamp": datetime.utcnow().isoformat(),
                    "observation_id": observation.id
                }
                
                # Broadcast the event
                await broadcast_detection_event(event_data)
        
        return FrameProcessResult(
            success=True,
            task_id=f"sync_{datetime.utcnow().timestamp()}",
            message=f"Frame processed successfully. Found {len(observations)} plates.",
            detections=detection_results
        )
        
    except Exception as e:
        logger.error(f"Error processing frame: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing frame: {str(e)}"
        )


@router.post("/detect/base64", response_model=FrameProcessResult)
async def detect_from_base64(
    frame: FrameSubmit,
    db: Session = Depends(get_database)
):
    """
    Submit a base64 encoded frame for plate detection.
    """
    # Validate gate exists
    gate = crud.get_gate_by_code(db, frame.gate_code)
    if not gate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Gate '{frame.gate_code}' not found"
        )
    
    if not frame.image_base64:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="image_base64 is required"
        )
    
    # Direct processing - no Celery needed
    try:
        from app.anpr.detector import get_detector
        
        # Decode image
        image_data = base64.b64decode(frame.image_base64)
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid image format"
            )
        
        # Get detector and process immediately
        detector = get_detector()
        detections = detector.detect_plates(img)
        
        # Process detections and save to database
        observations = []
        detection_results = []
        
        for detection in detections:
            # detection is a tuple: (plate_text, confidence, bbox)
            plate_text, confidence, bbox = detection
            
            if plate_text and confidence > 0.5:
                # Create observation record
                observation = crud.create_observation(
                    db=db,
                    plate_text=plate_text,
                    gate_id=gate.id,
                    confidence=confidence,
                    bbox_json=str(bbox),
                    observed_at=frame.timestamp or datetime.utcnow()
                )
                observations.append(observation)
                
                # Add to detection results for API response
                detection_results.append({
                    "plate_text": plate_text,
                    "confidence": confidence,
                    "bbox": bbox,
                    "gate_code": frame.gate_code,
                    "timestamp": (frame.timestamp or datetime.utcnow()).isoformat(),
                    "observation_id": observation.id
                })
                
                # Broadcast detection event via WebSocket
                from app.main import broadcast_detection_event
                
                event_data = {
                    "event_type": "ENTRY",
                    "plate_text": plate_text,
                    "gate_code": frame.gate_code,
                    "confidence": confidence,
                    "timestamp": (frame.timestamp or datetime.utcnow()).isoformat(),
                    "observation_id": observation.id
                }
                
                # Broadcast the event
                await broadcast_detection_event(event_data)
        
        return FrameProcessResult(
            success=True,
            task_id=f"sync_{datetime.utcnow().timestamp()}",
            message=f"Frame processed successfully. Found {len(observations)} plates.",
            detections=detection_results
        )
        
    except Exception as e:
        logger.error(f"Error processing frame: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing frame: {str(e)}"
        )


@router.get("/observations", response_model=List[ObservationResponse])
def list_observations(
    plate: Optional[str] = None,
    gate_id: Optional[int] = None,
    limit: int = 100,
    db: Session = Depends(get_database)
):
    """
    List plate observations with optional filters.
    """
    query = db.query(crud.Observation)
    
    if plate:
        query = query.filter(crud.Observation.plate_text == plate)
    
    if gate_id:
        query = query.filter(crud.Observation.gate_id == gate_id)
    
    observations = query.order_by(crud.Observation.observed_at.desc()).limit(limit).all()
    
    return observations


@router.get("/observations/{observation_id}", response_model=ObservationResponse)
def get_observation(observation_id: int, db: Session = Depends(get_database)):
    """Get a specific observation by ID."""
    observation = db.query(crud.Observation).filter(
        crud.Observation.id == observation_id
    ).first()
    
    if not observation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Observation {observation_id} not found"
        )
    
    return observation
