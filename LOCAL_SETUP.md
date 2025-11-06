# Local Development Setup (Without Docker)

## Prerequisites

1. **Python 3.11 or higher**
2. **MariaDB or MySQL** (or use SQLite for testing)
3. **Redis** (optional, can skip for basic testing)

## Step 1: Check Python Version

```powershell
python --version
# Should show Python 3.11 or higher
```

If you don't have Python 3.11+, download from: https://www.python.org/downloads/

## Step 2: Create Virtual Environment

```powershell
# Navigate to project directory
cd "A:\D drive\python\vn-extract"

# Create virtual environment
python -m venv venv

# Activate it
.\venv\Scripts\Activate.ps1
```

If you get an execution policy error, run:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

## Step 3: Install Dependencies

```powershell
# Upgrade pip
python -m pip install --upgrade pip

# Install backend dependencies
pip install -r backend/requirements.txt
```

## Step 4: Setup Environment Variables

```powershell
# Copy environment template
Copy-Item .env.example .env

# Edit .env file (use Notepad or VS Code)
notepad .env
```

For local development without Docker, update these settings:
```env
# Use SQLite for testing (no MariaDB needed)
DATABASE_URL=sqlite:///./toll_system.db

# Skip Redis (optional)
REDIS_URL=redis://localhost:6379/0

# Use local paths
MODEL_PATH=./models/best.pt
UPLOAD_DIR=./uploads
```

## Step 5: Download YOLO Model (Optional)

```powershell
# Create models directory
New-Item -ItemType Directory -Force -Path "./models"

# Option A: Use pretrained YOLOv8 (auto-downloads)
# The app will download yolov8n.pt automatically on first run

# Option B: Use custom trained model
# Place your trained model at: ./models/best.pt
```

## Step 6: Initialize Database

```powershell
# Set Python path
$env:PYTHONPATH = "A:\D drive\python\vn-extract\backend"

# Run migrations
cd backend
alembic upgrade head

# Go back to root
cd ..
```

## Step 7: Start the Application

### Option A: Run FastAPI Only (No Background Workers)

```powershell
# Activate venv if not already active
.\venv\Scripts\Activate.ps1

# Set Python path
$env:PYTHONPATH = "A:\D drive\python\vn-extract\backend"

# Start FastAPI server
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Access the application:
- **Web UI**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

### Option B: Run With Celery Worker (For Background Processing)

**Terminal 1 - FastAPI:**
```powershell
.\venv\Scripts\Activate.ps1
$env:PYTHONPATH = "A:\D drive\python\vn-extract\backend"
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Celery Worker (requires Redis):**
```powershell
.\venv\Scripts\Activate.ps1
$env:PYTHONPATH = "A:\D drive\python\vn-extract\backend"
cd backend
celery -A app.anpr.worker worker --loglevel=info --pool=solo
```

Note: Celery on Windows requires `--pool=solo` flag.

## Step 8: Test the System

### Test 1: Health Check
```powershell
# In a new terminal
curl http://localhost:8000/health
```

### Test 2: Create a Test Gate
```powershell
curl -X POST "http://localhost:8000/api/v1/gates/" `
  -H "Content-Type: application/json" `
  -d '{\"code\":\"G001\",\"name\":\"Test Gate\",\"location\":\"Test Location\",\"is_entry\":true}'
```

### Test 3: Open Web UI
Open browser and navigate to: http://localhost:8000

## Troubleshooting

### Issue: Module not found errors
```powershell
# Make sure PYTHONPATH is set
$env:PYTHONPATH = "A:\D drive\python\vn-extract\backend"
```

### Issue: Database errors
```powershell
# Check database URL in .env
# For SQLite, use: sqlite:///./toll_system.db
# Make sure the database file is created
```

### Issue: YOLO/EasyOCR errors
```powershell
# These models download on first use
# Make sure you have internet connection
# First run may take 5-10 minutes to download models
```

### Issue: Port already in use
```powershell
# Check what's using port 8000
netstat -ano | findstr :8000

# Use a different port
uvicorn app.main:app --reload --host 0.0.0.0 --port 8080
```

### Issue: Redis connection error
```powershell
# If you don't have Redis installed, you can:
# 1. Skip Celery worker (use FastAPI only)
# 2. Or install Redis from: https://redis.io/download
# 3. Or use Docker just for Redis:
docker run -d -p 6379:6379 redis:7-alpine
```

## Quick Command Reference

```powershell
# Activate environment
.\venv\Scripts\Activate.ps1

# Start application (simple mode)
$env:PYTHONPATH = "A:\D drive\python\vn-extract\backend"
cd backend
uvicorn app.main:app --reload --port 8000

# Run tests
pytest tests/ -v

# Check logs
# Logs will appear in the terminal where uvicorn is running

# Stop application
# Press Ctrl+C in the terminal
```

## Next Steps

1. ✅ Application is running at http://localhost:8000
2. 📖 Read the API documentation at http://localhost:8000/docs
3. 🎥 Test with your camera from the web UI
4. 📊 Check the QUICKSTART.md for API usage examples

## Production Deployment

For production, **Docker is highly recommended** as it:
- Bundles all dependencies
- Ensures consistent environment
- Includes database, Redis, and workers
- Provides better isolation and security

See INSTALL_DOCKER.md for Docker installation guide.
