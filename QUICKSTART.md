# Quick Reference Guide

## 🚀 Common Commands

### Docker Operations

```powershell
# Start all services
docker-compose up -d

# Start with rebuild
docker-compose up --build -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f app
docker-compose logs -f worker

# Restart a service
docker-compose restart app

# Scale workers
docker-compose up --scale worker=4 -d

# Remove all containers and volumes
docker-compose down -v
```

### Database Operations

```powershell
# Access MariaDB shell
docker-compose exec db mysql -u tolluser -p toll_system

# Run migrations
docker-compose exec app alembic upgrade head

# Create new migration
docker-compose exec app alembic revision --autogenerate -m "description"

# Rollback migration
docker-compose exec app alembic downgrade -1

# View migration history
docker-compose exec app alembic history
```

### Application Management

```powershell
# Access app shell
docker-compose exec app bash

# Access worker shell
docker-compose exec worker bash

# View Python packages
docker-compose exec app pip list

# Run Python script in container
docker-compose exec app python scripts/capture_rtsp.py --help
```

### Testing

```powershell
# Run all tests in container
docker-compose exec app pytest tests/ -v

# Run specific test file
docker-compose exec app pytest tests/test_anpr_utils.py -v

# Run with coverage
docker-compose exec app pytest tests/ --cov=app --cov-report=html

# Run tests locally (requires dependencies installed)
cd backend
pytest tests/ -v
```

## 📡 API Quick Reference

### Gates

```powershell
# List all gates
curl http://localhost:8000/api/v1/gates/

# Create gate
curl -X POST http://localhost:8000/api/v1/gates/ `
  -H "Content-Type: application/json" `
  -d '{\"code\":\"GATE_KA03\",\"name\":\"Test Gate\",\"latitude\":12.0,\"longitude\":77.0}'

# Get gate by code
curl http://localhost:8000/api/v1/gates/code/GATE_KA01
```

### Plate Detection

```powershell
# Submit frame from file
curl -X POST http://localhost:8000/api/v1/plates/detect `
  -F "gate_code=GATE_KA01" `
  -F "file=@image.jpg"

# List observations
curl http://localhost:8000/api/v1/plates/observations?limit=10

# Filter by plate
curl "http://localhost:8000/api/v1/plates/observations?plate=KA01AB1234"
```

### Trips & Tolls

```powershell
# List all trips
curl http://localhost:8000/api/v1/tolls/trips

# Get trips for plate
curl "http://localhost:8000/api/v1/tolls/trips?plate=KA01AB1234"

# Filter by status
curl "http://localhost:8000/api/v1/tolls/trips?status=OPEN"

# Calculate toll
curl -X POST http://localhost:8000/api/v1/tolls/calculate `
  -H "Content-Type: application/json" `
  -d '{\"entry_gate_id\":1,\"exit_gate_id\":2,\"vehicle_type\":\"CAR\"}'

# Daily summary
curl "http://localhost:8000/api/v1/tolls/summary/daily?date=2025-01-15"

# Gate summary
curl http://localhost:8000/api/v1/tolls/summary/gates
```

## 🛠️ Troubleshooting

### Service Won't Start

```powershell
# Check service status
docker-compose ps

# View service logs
docker-compose logs app

# Rebuild from scratch
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

### Database Issues

```powershell
# Check database is running
docker-compose exec db mysql -u root -p -e "SHOW DATABASES;"

# Reset database (WARNING: deletes all data)
docker-compose down -v
docker-compose up db -d
sleep 10
docker-compose up -d
```

### Worker Not Processing

```powershell
# Check worker logs
docker-compose logs -f worker

# Check Redis connection
docker-compose exec redis redis-cli ping

# Restart worker
docker-compose restart worker

# Check task queue
docker-compose exec app python -c "from app.anpr.worker import celery_app; print(celery_app.control.inspect().active())"
```

### Camera/Frame Issues

```powershell
# Test detection on sample image
curl -X POST http://localhost:8000/api/v1/plates/detect `
  -F "gate_code=GATE_KA01" `
  -F "file=@sample.jpg"

# Check YOLO model downloaded
docker-compose exec worker ls -lh /app/models/

# Test EasyOCR
docker-compose exec worker python -c "import easyocr; reader = easyocr.Reader(['en']); print('OK')"
```

## 🔧 Configuration Changes

### Update Environment Variables

1. Edit `.env` file
2. Restart services:
```powershell
docker-compose down
docker-compose up -d
```

### Change Confidence Thresholds

Edit `.env`:
```
YOLO_CONFIDENCE_THRESHOLD=0.6
OCR_CONFIDENCE_THRESHOLD=0.7
```

### Adjust Worker Concurrency

Edit `docker-compose.yml`:
```yaml
worker:
  command: celery -A app.anpr.worker.celery_app worker --loglevel=info --concurrency=4
```

## 📊 Monitoring

### View System Stats

```powershell
# Container stats
docker stats

# Disk usage
docker system df

# View active connections
docker-compose exec db mysql -u root -p -e "SHOW PROCESSLIST;"

# Redis info
docker-compose exec redis redis-cli info
```

### Check Health

```powershell
# Application health
curl http://localhost:8000/health

# API info
curl http://localhost:8000/api/v1/info
```

## 🧪 Development Workflow

### Code Changes

1. Make changes to code
2. If backend changes:
   ```powershell
   docker-compose restart app
   # or for worker changes
   docker-compose restart worker
   ```
3. View logs to verify
4. Test endpoints

### Database Schema Changes

1. Modify `backend/app/db/models.py`
2. Generate migration:
   ```powershell
   docker-compose exec app alembic revision --autogenerate -m "add new field"
   ```
3. Review migration in `alembic/versions/`
4. Apply migration:
   ```powershell
   docker-compose exec app alembic upgrade head
   ```

### Add New Endpoint

1. Create/modify file in `backend/app/api/v1/`
2. Import router in `backend/app/main.py`
3. Restart app:
   ```powershell
   docker-compose restart app
   ```
4. Check docs: http://localhost:8000/docs

## 🎓 Learning Resources

- FastAPI Docs: https://fastapi.tiangolo.com/
- YOLOv8 Docs: https://docs.ultralytics.com/
- EasyOCR Docs: https://github.com/JaidedAI/EasyOCR
- Celery Docs: https://docs.celeryq.dev/
- SQLAlchemy Docs: https://docs.sqlalchemy.org/

## 💡 Tips

1. **Use OpenAPI docs**: http://localhost:8000/docs for interactive API testing
2. **Monitor logs**: Keep logs open during development
3. **Test with sample images**: Keep test plate images handy
4. **Backup database**: Before major changes, backup the database
5. **Use version control**: Commit frequently during development
