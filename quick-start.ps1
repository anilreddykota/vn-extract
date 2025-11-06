# Toll System Quick Start
Write-Host "Starting Expressway Toll System Setup..." -ForegroundColor Cyan

# Step 1: Create venv
Write-Host "`n[1/8] Creating virtual environment..."
if (-not (Test-Path "venv")) {
    py -m venv venv
    Write-Host "  Done!" -ForegroundColor Green
} else {
    Write-Host "  Already exists!" -ForegroundColor Green
}

# Step 2: Activate venv
Write-Host "`n[2/8] Activating virtual environment..."
& ".\venv\Scripts\Activate.ps1"
Write-Host "  Done!" -ForegroundColor Green

# Step 3: Upgrade pip
Write-Host "`n[3/8] Upgrading pip..."
python -m pip install --upgrade pip --quiet
Write-Host "  Done!" -ForegroundColor Green

# Step 4: Install dependencies
Write-Host "`n[4/8] Installing dependencies (this takes 3-5 minutes)..."
pip install -r backend\requirements.txt
Write-Host "  Done!" -ForegroundColor Green

# Step 5: Setup .env
Write-Host "`n[5/8] Configuring environment..."
if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
    (Get-Content .env) -replace 'DATABASE_URL=.*', 'DATABASE_URL=sqlite:///./toll_system.db' | Set-Content .env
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
alembic upgrade head
Pop-Location
Write-Host "  Done!" -ForegroundColor Green

# Step 8: Start server
Write-Host "`n[8/8] Starting server..." -ForegroundColor Yellow
Write-Host "`nAccess at: http://localhost:8000" -ForegroundColor Cyan
Write-Host "API Docs:  http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "`nPress Ctrl+C to stop`n" -ForegroundColor Gray

Push-Location backend
$env:PYTHONPATH = "$PWD\..\backend"
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
Pop-Location
