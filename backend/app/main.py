"""FastAPI main application."""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.templating import Jinja2Templates
import socketio
from app.config import settings
from app.api.v1 import gates, plates, tolls, video_stream

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Socket.IO server
sio = socketio.AsyncServer(async_mode='asgi', cors_allowed_origins='*')
socket_app = socketio.ASGIApp(sio)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    logger.info("Starting Toll System Application")
    logger.info(f"Environment: {settings.app_env}")
    logger.info(f"Debug mode: {settings.debug}")
    
    # Initialize detector (warm up models)
    try:
        from app.anpr.detector import get_detector
        detector = get_detector()
        logger.info("ANPR detector initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize ANPR detector: {e}")
    
    yield
    
    logger.info("Shutting down Toll System Application")


# Create FastAPI app
app = FastAPI(
    title="Expressway Toll System",
    description="ANPR-based toll collection system with YOLOv8 and EasyOCR",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Socket.IO
app.mount("/socket.io", socket_app)

# Templates
try:
    templates = Jinja2Templates(directory="../frontend/templates")
except:
    # Fallback if templates directory doesn't exist
    templates = None
    logger.warning("Templates directory not found")

# Static files
try:
    app.mount("/static", StaticFiles(directory="../frontend/static"), name="static")
except:
    logger.warning("Static files directory not found")

# Include API routers
app.include_router(gates.router, prefix="/api/v1")
app.include_router(plates.router, prefix="/api/v1")
app.include_router(tolls.router, prefix="/api/v1")
app.include_router(video_stream.router, prefix="/api/v1")


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve frontend UI."""
    if templates:
        return templates.TemplateResponse("index.html", {"request": request})
    else:
        return HTMLResponse(
            content="<h1>Toll System API</h1><p>Visit <a href='/docs'>/docs</a> for API documentation</p>"
        )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "environment": settings.app_env,
        "version": "1.0.0"
    }


@app.get("/api/v1/info")
async def api_info():
    """API information endpoint."""
    return {
        "name": "Expressway Toll System API",
        "version": "1.0.0",
        "endpoints": {
            "gates": "/api/v1/gates",
            "plates": "/api/v1/plates",
            "tolls": "/api/v1/tolls",
            "docs": "/docs",
            "health": "/health"
        }
    }


# Socket.IO events
@sio.event
async def connect(sid, environ):
    """Handle client connection."""
    logger.info(f"Client connected: {sid}")
    await sio.emit('message', {'data': 'Connected to Toll System'}, room=sid)


@sio.event
async def disconnect(sid):
    """Handle client disconnection."""
    logger.info(f"Client disconnected: {sid}")


@sio.event
async def subscribe_events(sid, data):
    """Subscribe to live detection events."""
    logger.info(f"Client {sid} subscribed to events")
    await sio.emit('subscribed', {'status': 'success'}, room=sid)


# Utility function to broadcast live events
async def broadcast_detection_event(event_data: dict):
    """
    Broadcast detection event to all connected clients.
    
    Args:
        event_data: Event data to broadcast
    """
    await sio.emit('detection_event', event_data)


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "detail": str(exc) if settings.debug else "An error occurred"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
