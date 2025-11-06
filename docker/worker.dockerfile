# Dockerfile for Celery worker
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies including OpenCV dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libopencv-dev \
    wget \
    curl \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY backend/requirements.txt /app/requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Download YOLOv8 model (optional - can be done at runtime)
RUN mkdir -p /app/models && \
    wget -q https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt -O /app/models/yolov8n.pt

# Copy application code
COPY backend /app/backend
COPY alembic /app/alembic
COPY alembic.ini /app/alembic.ini
COPY .env.example /app/.env

# Set Python path
ENV PYTHONPATH=/app/backend
ENV YOLO_MODEL_PATH=/app/models/yolov8n.pt

# Default command (overridden in docker-compose)
CMD ["celery", "-A", "app.anpr.worker.celery_app", "worker", "--loglevel=info", "--concurrency=2"]
