# Expressway Toll System - Quick Setup Script
# Run this script to set up the project for the first time

Write-Host "🚗 Expressway Toll System - Setup Script" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Docker is installed
Write-Host "Checking prerequisites..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version
    Write-Host "✓ Docker found: $dockerVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker not found. Please install Docker Desktop first." -ForegroundColor Red
    Write-Host "  Download from: https://www.docker.com/products/docker-desktop" -ForegroundColor Yellow
    exit 1
}

try {
    $composeVersion = docker-compose --version
    Write-Host "✓ Docker Compose found: $composeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Docker Compose not found." -ForegroundColor Red
    exit 1
}

Write-Host ""

# Check if .env exists
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file from template..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created" -ForegroundColor Green
    Write-Host ""
    Write-Host "⚠️  IMPORTANT: Please review and update .env with your passwords!" -ForegroundColor Yellow
    Write-Host "   Especially: MARIADB_ROOT_PASSWORD, MARIADB_PASSWORD, SECRET_KEY" -ForegroundColor Yellow
    Write-Host ""
    
    $continue = Read-Host "Continue with default values? (y/n)"
    if ($continue -ne "y") {
        Write-Host "Please edit .env and run this script again." -ForegroundColor Yellow
        exit 0
    }
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}

Write-Host ""

# Create required directories
Write-Host "Creating required directories..." -ForegroundColor Yellow
$directories = @("uploads", "alembic/versions")
foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "✓ Created $dir" -ForegroundColor Green
    } else {
        Write-Host "✓ $dir already exists" -ForegroundColor Green
    }
}

Write-Host ""

# Ask user what to do
Write-Host "What would you like to do?" -ForegroundColor Cyan
Write-Host "1. Build and start all services (recommended for first time)" -ForegroundColor White
Write-Host "2. Start services (if already built)" -ForegroundColor White
Write-Host "3. Stop all services" -ForegroundColor White
Write-Host "4. View logs" -ForegroundColor White
Write-Host "5. Run tests" -ForegroundColor White
Write-Host "6. Exit" -ForegroundColor White
Write-Host ""

$choice = Read-Host "Enter your choice (1-6)"

switch ($choice) {
    "1" {
        Write-Host ""
        Write-Host "Building and starting all services..." -ForegroundColor Yellow
        Write-Host "This may take several minutes on first run..." -ForegroundColor Yellow
        Write-Host ""
        
        docker-compose up --build -d
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host ""
            Write-Host "✓ Services started successfully!" -ForegroundColor Green
            Write-Host ""
            Write-Host "Waiting for services to be ready..." -ForegroundColor Yellow
            Start-Sleep -Seconds 10
            
            Write-Host ""
            Write-Host "🎉 Setup complete! Access your application at:" -ForegroundColor Green
            Write-Host ""
            Write-Host "  Web UI:        http://localhost:8000" -ForegroundColor Cyan
            Write-Host "  API Docs:      http://localhost:8000/docs" -ForegroundColor Cyan
            Write-Host "  Health Check:  http://localhost:8000/health" -ForegroundColor Cyan
            Write-Host ""
            Write-Host "📊 View logs with: docker-compose logs -f" -ForegroundColor Yellow
            Write-Host "🛑 Stop services with: docker-compose down" -ForegroundColor Yellow
            Write-Host ""
        } else {
            Write-Host ""
            Write-Host "✗ Failed to start services. Check logs with: docker-compose logs" -ForegroundColor Red
        }
    }
    
    "2" {
        Write-Host ""
        Write-Host "Starting services..." -ForegroundColor Yellow
        docker-compose up -d
        
        if ($LASTEXITCODE -eq 0) {
            Write-Host "✓ Services started!" -ForegroundColor Green
            Write-Host "Access at: http://localhost:8000" -ForegroundColor Cyan
        }
    }
    
    "3" {
        Write-Host ""
        Write-Host "Stopping services..." -ForegroundColor Yellow
        docker-compose down
        Write-Host "✓ Services stopped" -ForegroundColor Green
    }
    
    "4" {
        Write-Host ""
        Write-Host "Showing logs (Ctrl+C to exit)..." -ForegroundColor Yellow
        docker-compose logs -f
    }
    
    "5" {
        Write-Host ""
        Write-Host "Running tests..." -ForegroundColor Yellow
        Write-Host ""
        
        # Check if Python is installed
        try {
            python --version
            Write-Host "Installing test dependencies..." -ForegroundColor Yellow
            pip install -r backend/requirements.txt
            
            Write-Host "Running pytest..." -ForegroundColor Yellow
            Set-Location backend
            $env:PYTHONPATH = "."
            pytest tests/ -v
            Set-Location ..
        } catch {
            Write-Host "✗ Python not found. Please install Python 3.11+ to run tests." -ForegroundColor Red
            Write-Host "  Or run tests in Docker: docker-compose run app pytest tests/" -ForegroundColor Yellow
        }
    }
    
    "6" {
        Write-Host "Goodbye! 👋" -ForegroundColor Cyan
        exit 0
    }
    
    default {
        Write-Host "Invalid choice. Please run the script again." -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "For more information, see README.md" -ForegroundColor Cyan
Write-Host ""
