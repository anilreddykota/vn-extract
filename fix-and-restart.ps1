# Fix Database and Restart Server
Write-Host "Fixing database and restarting..." -ForegroundColor Cyan

# Stop any running servers
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2

# Activate venv first
& .\venv\Scripts\Activate.ps1

# Set Python path
$env:PYTHONPATH = "$PWD\backend"

# Run database migration from root directory (where alembic.ini is)
Write-Host "Running database migration..." -ForegroundColor Yellow
.\venv\Scripts\python.exe -m alembic upgrade head

# Start server 
Write-Host "Starting server..." -ForegroundColor Green
Push-Location backend
..\venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 --log-level info
Pop-Location