# Restart Toll System Server
Write-Host "Restarting Toll System..." -ForegroundColor Cyan

# Stop any running Python processes
Get-Process python -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2

# Start server
Write-Host "Starting server..." -ForegroundColor Green
Push-Location backend
$env:PYTHONPATH = (Get-Location).Parent.FullName + "\backend"
Start-Process -FilePath "..\venv\Scripts\python.exe" -ArgumentList "-m", "uvicorn", "app.main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"
Pop-Location

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Server restarted!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Web UI:   http://localhost:8000"
Write-Host "  API Docs: http://localhost:8000/docs"
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Check browser to verify it's working!"