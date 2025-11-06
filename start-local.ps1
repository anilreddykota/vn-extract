# Quick Start Script for Toll System (No Docker)
# This script sets up and runs the application locally

Write-Host "`n================================" -ForegroundColor Cyan
Write-Host "Expressway Toll System - Quick Start" -ForegroundColor Cyan
Write-Host "================================`n" -ForegroundColor Cyan

# Step 1: Check Python
Write-Host "Step 1: Checking Python..." -ForegroundColor Yellow
$pythonCheck = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCheck) {
    Write-Host "ERROR: Python not found!" -ForegroundColor Red
    Write-Host "Please install Python 3.11+ from https://www.python.org/downloads/`n" -ForegroundColor Yellow
    exit 1
}
$pythonVersion = python --version
Write-Host "  Found: $pythonVersion" -ForegroundColor Green

# Step 2: Create virtual environment
Write-Host "`nStep 2: Setting up virtual environment..." -ForegroundColor Yellow
if (-not (Test-Path "venv")) {
    Write-Host "  Creating virtual environment..." -ForegroundColor Gray
    python -m venv venv
    Write-Host "  Created!" -ForegroundColor Green
} else {
    Write-Host "  Already exists!" -ForegroundColor Green
}

# Step 3: Activate virtual environment
Write-Host "`nStep 3: Activating virtual environment..." -ForegroundColor Yellow
$activateScript = Join-Path $PWD "venv\Scripts\Activate.ps1"
if (Test-Path $activateScript) {
    & $activateScript
    Write-Host "  Activated!" -ForegroundColor Green
} else {
    Write-Host "ERROR: Cannot find activation script" -ForegroundColor Red
    exit 1
}

# Step 4: Install dependencies
Write-Host "`nStep 4: Installing dependencies..." -ForegroundColor Yellow
Write-Host "  This will take a few minutes. Please wait..." -ForegroundColor Gray
if (Test-Path "backend\requirements.txt") {
    python -m pip install --upgrade pip --quiet
    pip install -r backend\requirements.txt --quiet
    Write-Host "  Installed!" -ForegroundColor Green
} else {
    Write-Host "ERROR: backend\requirements.txt not found" -ForegroundColor Red
    exit 1
}

# Step 5: Setup environment file
Write-Host "`nStep 5: Setting up environment..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Copy-Item .env.example .env
        
        # Configure for local SQLite
        $envContent = Get-Content .env -Raw
        $envContent = $envContent -replace 'DATABASE_URL=.*', 'DATABASE_URL=sqlite:///./toll_system.db'
        $envContent = $envContent -replace 'MODEL_PATH=.*', 'MODEL_PATH=./models/yolov8n.pt'
        $envContent = $envContent -replace 'UPLOAD_DIR=.*', 'UPLOAD_DIR=./uploads'
        Set-Content .env $envContent
        
        Write-Host "  Created .env file (configured for SQLite)" -ForegroundColor Green
    } else {
        Write-Host "ERROR: .env.example not found" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "  .env already exists" -ForegroundColor Green
}

# Step 6: Create directories
Write-Host "`nStep 6: Creating directories..." -ForegroundColor Yellow
$directories = @("uploads", "models", "logs")
foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
    }
}
Write-Host "  Created: uploads, models, logs" -ForegroundColor Green

# Step 7: Initialize database
Write-Host "`nStep 7: Initializing database..." -ForegroundColor Yellow
$env:PYTHONPATH = Join-Path $PWD "backend"
Push-Location backend
$alembicCheck = alembic upgrade head 2>&1
Pop-Location
if ($LASTEXITCODE -eq 0) {
    Write-Host "  Database initialized!" -ForegroundColor Green
} else {
    Write-Host "  Warning: Database initialization may have issues" -ForegroundColor Yellow
    Write-Host "  $alembicCheck" -ForegroundColor Gray
}

# All done!
Write-Host "`n================================" -ForegroundColor Green
Write-Host "Setup Complete! 🎉" -ForegroundColor Green
Write-Host "================================`n" -ForegroundColor Green

Write-Host "Starting the application...`n" -ForegroundColor Cyan
Write-Host "Access URLs:" -ForegroundColor White
Write-Host "  Web UI:       " -NoNewline; Write-Host "http://localhost:8000" -ForegroundColor Cyan
Write-Host "  API Docs:     " -NoNewline; Write-Host "http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "  Health Check: " -NoNewline; Write-Host "http://localhost:8000/health" -ForegroundColor Cyan
Write-Host "`nPress Ctrl+C to stop the server`n" -ForegroundColor Gray

Write-Host "Starting server in 3 seconds..." -ForegroundColor Yellow
Start-Sleep -Seconds 3

# Start the FastAPI application
Push-Location backend
$env:PYTHONPATH = (Get-Location).Parent.FullName + "\backend"
Write-Host "`nServer starting... Please wait for 'Application startup complete' message`n" -ForegroundColor Yellow
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
Pop-Location
