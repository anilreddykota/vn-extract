# Toll System Starter - Using Python 3.12
Write-Host "Starting Expressway Toll System (Python 3.12)..." -ForegroundColor Cyan

# Use Python 3.12 specifically
$python312 = "C:\Users\anilr\AppData\Local\Programs\Python\Python312\python.exe"

# Step 1: Create venv with Python 3.12
Write-Host "`n[1/8] Creating virtual environment with Python 3.12..."
if (-not (Test-Path "venv")) {
    & $python312 -m venv venv
    Write-Host "  Done!" -ForegroundColor Green
} else {
    Write-Host "  Removing old venv..."
    Remove-Item -Recurse -Force venv
    & $python312 -m venv venv
    Write-Host "  Recreated with Python 3.12!" -ForegroundColor Green
}

# Step 2: Activate venv
Write-Host "`n[2/8] Activating virtual environment..."
& ".\venv\Scripts\Activate.ps1"
Write-Host "  Done!" -ForegroundColor Green

# Step 3: Upgrade pip
Write-Host "`n[3/8] Upgrading pip..."
python -m pip install --upgrade pip --quiet
Write-Host "  Done!" -ForegroundColor Green

# Step 4: Install dependencies (one by one for better error handling)
Write-Host "`n[4/8] Installing dependencies (5-10 minutes)..."
Write-Host "  Installing web framework..."
pip install fastapi==0.109.0 uvicorn[standard]==0.27.0 python-multipart==0.0.6 python-socketio==5.11.0 aiofiles==23.2.1 --quiet

Write-Host "  Installing database tools..."
pip install sqlalchemy==2.0.25 alembic==1.13.1 pymysql==1.1.0 cryptography==42.0.0 --quiet

Write-Host "  Installing task queue..."
pip install celery==5.3.6 redis==5.0.1 --quiet

Write-Host "  Installing AI/ML libraries (this is the longest part)..."
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu --quiet
pip install ultralytics==8.1.11 --quiet
pip install easyocr==1.7.1 --quiet
pip install opencv-python-headless==4.9.0.80 --quiet

Write-Host "  Installing other dependencies..."
pip install pillow==10.2.0 python-jose==3.3.0 passlib==1.7.4 bcrypt==4.1.2 python-dotenv==1.0.0 pydantic-settings==2.1.0 --quiet

Write-Host "  Installing dev tools..."
pip install pytest==7.4.4 pytest-asyncio==0.23.3 httpx==0.26.0 --quiet

Write-Host "  All dependencies installed!" -ForegroundColor Green

# Step 5: Setup .env
Write-Host "`n[5/8] Configuring environment..."
if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
    (Get-Content .env) -replace 'DATABASE_URL=.*', 'DATABASE_URL=sqlite:///./toll_system.db' | Set-Content .env
    (Get-Content .env) -replace 'MODEL_PATH=.*', 'MODEL_PATH=./models/yolov8n.pt' | Set-Content .env
    Write-Host "  Done!" -ForegroundColor Green
} else {
    Write-Host "  Already configured!" -ForegroundColor Green
}

# Step 6: Create directories
Write-Host "`n[6/8] Creating directories..."
New-Item -ItemType Directory -Force -Path "uploads","models","logs" | Out-Null
Write-Host "  Done!" -ForegroundColor Green

# Step 7: Initialize database
Write-Host "`n[7/8] Initializing database..."
$env:PYTHONPATH = "$PWD\backend"
Push-Location backend
python -m alembic upgrade head
Pop-Location
Write-Host "  Done!" -ForegroundColor Green

# Step 8: Start server
Write-Host "`n[8/8] Starting server..." -ForegroundColor Green
Write-Host "`n============================================" -ForegroundColor Cyan
Write-Host "  Expressway Toll System is RUNNING!" -ForegroundColor Green
Write-Host "============================================" -ForegroundColor Cyan
Write-Host "`nAccess URLs:" -ForegroundColor White
Write-Host "  Web UI:    " -NoNewline; Write-Host "http://localhost:8000" -ForegroundColor Yellow
Write-Host "  API Docs:  " -NoNewline; Write-Host "http://localhost:8000/docs" -ForegroundColor Yellow
Write-Host "  Health:    " -NoNewline; Write-Host "http://localhost:8000/health" -ForegroundColor Yellow
Write-Host "`nPress Ctrl+C to stop the server`n" -ForegroundColor Gray

Push-Location backend
$env:PYTHONPATH = (Get-Location).Parent.FullName + "\backend"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
Pop-Location
