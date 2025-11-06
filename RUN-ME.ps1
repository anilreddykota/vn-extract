# Expressway Toll System - Simple Starter
Write-Host "Setting up Toll System..." -ForegroundColor Cyan

# Use actual Python 3.11
$python = "C:\Users\anilr\AppData\Local\Programs\Python\Python311\python.exe"

# Step 1
Write-Host "[1/6] Creating Python environment..."
if (Test-Path "venv") { Remove-Item -Recurse -Force venv }
& $python -m venv venv
& .\venv\Scripts\Activate.ps1
Write-Host "Done" -ForegroundColor Green

# Step 2
Write-Host "[2/6] Installing dependencies (this takes 10+ minutes)..."
.\venv\Scripts\pip.exe install --upgrade pip > $null 2>&1
.\venv\Scripts\pip.exe install fastapi uvicorn python-multipart python-socketio aiofiles
.\venv\Scripts\pip.exe install sqlalchemy alembic pymysql cryptography
.\venv\Scripts\pip.exe install celery redis
.\venv\Scripts\pip.exe install torch torchvision --index-url https://download.pytorch.org/whl/cpu
.\venv\Scripts\pip.exe install ultralytics easyocr opencv-python-headless
.\venv\Scripts\pip.exe install pillow python-jose passlib bcrypt python-dotenv pydantic-settings
.\venv\Scripts\pip.exe install pytest pytest-asyncio httpx
Write-Host "Done" -ForegroundColor Green

# Step 3
Write-Host "[3/6] Configuring..."
if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
    (Get-Content .env) -replace 'DATABASE_URL=.*', 'DATABASE_URL=sqlite:///./toll_system.db' | Set-Content .env
}
New-Item -ItemType Directory -Force -Path uploads,models,logs > $null 2>&1
Write-Host "Done" -ForegroundColor Green

# Step 4
Write-Host "[4/6] Creating database..."
$env:PYTHONPATH = "$PWD\backend"
Push-Location backend
..\venv\Scripts\python.exe -m alembic upgrade head
Pop-Location
Write-Host "Done" -ForegroundColor Green

# Step 5
Write-Host "[5/6] All set! Starting server..." -ForegroundColor Green
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Expressway Toll System ONLINE" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Web UI:   http://localhost:8000"
Write-Host "  API Docs: http://localhost:8000/docs"
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Step 6
Push-Location backend
$env:PYTHONPATH = (Get-Location).Parent.FullName + "\backend"
..\venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
Pop-Location
