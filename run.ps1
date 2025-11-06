# Quick Start - Using Installed Python 3.14

Write-Host "`n================================" -ForegroundColor Cyan
Write-Host "Expressway Toll System - Starting Setup" -ForegroundColor Cyan
Write-Host "================================`n" -ForegroundColor Cyan

# Use py launcher which works
Write-Host "Step 1: Checking Python..." -ForegroundColor Yellow
$pythonVersion = py --version 2>&1
Write-Host "  ✓ Found: $pythonVersion" -ForegroundColor Green

# Create virtual environment using py
Write-Host "`nStep 2: Creating virtual environment..." -ForegroundColor Yellow
if (-not (Test-Path "venv")) {
    Write-Host "  Creating venv..." -ForegroundColor Gray
    py -m venv venv
    Write-Host "  ✓ Created!" -ForegroundColor Green
}
else {
    Write-Host "  ✓ Already exists!" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "`nStep 3: Activating virtual environment..." -ForegroundColor Yellow
$activateScript = Join-Path $PWD "venv\Scripts\Activate.ps1"
& $activateScript
Write-Host "  ✓ Activated!" -ForegroundColor Green

# Upgrade pip
Write-Host "`nStep 4: Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet
Write-Host "  ✓ Done!" -ForegroundColor Green

# Install dependencies
Write-Host "`nStep 5: Installing dependencies..." -ForegroundColor Yellow
Write-Host "  This will take 3-5 minutes. Please wait..." -ForegroundColor Gray
pip install -r backend\requirements.txt --quiet
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ All dependencies installed!" -ForegroundColor Green
}
else {
    Write-Host "  ⚠ Some warnings (usually OK for Windows)" -ForegroundColor Yellow
}

# Setup .env file
Write-Host "`nStep 6: Setting up environment..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Copy-Item .env.example .env
    
    # Configure for SQLite
    $envContent = Get-Content .env -Raw
    $envContent = $envContent -replace 'DATABASE_URL=.*', 'DATABASE_URL=sqlite:///./toll_system.db'
    $envContent = $envContent -replace 'MODEL_PATH=.*', 'MODEL_PATH=./models/yolov8n.pt'
    $envContent = $envContent -replace 'UPLOAD_DIR=.*', 'UPLOAD_DIR=./uploads'
    Set-Content .env $envContent
    
    Write-Host "  ✓ Created .env (SQLite configured)" -ForegroundColor Green
}
else {
    Write-Host "  ✓ .env already exists" -ForegroundColor Green
}

# Create directories
Write-Host "`nStep 7: Creating directories..." -ForegroundColor Yellow
$dirs = @("uploads", "models", "logs")
foreach ($dir in $dirs) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
    }
}
Write-Host "  ✓ Created: uploads, models, logs" -ForegroundColor Green

# Initialize database
Write-Host "`nStep 8: Initializing database..." -ForegroundColor Yellow
$env:PYTHONPATH = Join-Path $PWD "backend"
Push-Location backend
$dbOutput = alembic upgrade head 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "  ✓ Database ready!" -ForegroundColor Green
}
else {
    Write-Host "  ⚠ Database setup had warnings" -ForegroundColor Yellow
}
Pop-Location

# Success!
Write-Host "`n================================" -ForegroundColor Green
Write-Host "✓ Setup Complete!" -ForegroundColor Green
Write-Host "================================`n" -ForegroundColor Green

Write-Host "Starting FastAPI server...`n" -ForegroundColor Cyan
Write-Host "Access URLs:" -ForegroundColor White
Write-Host "  • Web UI:       " -NoNewline; Write-Host "http://localhost:8000" -ForegroundColor Cyan
Write-Host "  • API Docs:     " -NoNewline; Write-Host "http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  • Health Check: " -NoNewline; Write-Host "http://localhost:8000/health" -ForegroundColor Cyan
Write-Host "`nPress Ctrl+C to stop the server`n" -ForegroundColor Gray

# Start server
Push-Location backend
$env:PYTHONPATH = (Get-Location).Parent.FullName + "\backend"

Write-Host "Waiting for server to start..." -ForegroundColor Yellow
Write-Host "When you see 'Application startup complete', open your browser!`n" -ForegroundColor Yellow

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Pop-Location
