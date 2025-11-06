# 🚗 Expressway Toll System

A production-ready ANPR (Automatic Number Plate Recognition) toll collection system using YOLOv8 for plate detection and EasyOCR for text recognition. Built with FastAPI, Celery, and MariaDB.

## 🎯 Features

- **Real-time Plate Detection**: YOLOv8-based license plate detection from camera feeds
- **OCR Recognition**: EasyOCR for accurate plate text extraction (English uppercase + digits)
- **Entry/Exit Tracking**: Automatic trip tracking across multiple toll plazas
- **Dynamic Fare Calculation**: Distance-based toll calculation with vehicle type support
- **Live Monitoring**: Real-time web UI with Socket.IO for detection events
- **Scalable Architecture**: Celery workers for distributed frame processing
- **REST API**: Comprehensive API for integration and management
- **Docker Deployment**: Complete docker-compose setup for easy deployment

## 🏗️ Architecture

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│  Camera/    │─────▶│   FastAPI    │◀────▶│   MariaDB   │
│  RTSP Feed  │      │   Web App    │      │  Database   │
└─────────────┘      └──────────────┘      └─────────────┘
                            │
                            │ Redis
                            ▼
                     ┌──────────────┐
                     │    Celery    │
                     │   Workers    │
                     │  (YOLOv8 +   │
                     │   EasyOCR)   │
                     └──────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Git

### Installation

1. **Clone the repository**
```powershell
git clone <repo-url>
cd vn-extract
```

2. **Configure environment**
```powershell
Copy-Item .env.example .env
# Edit .env and update passwords/settings as needed
```

3. **Start all services**
```powershell
docker-compose up --build
```

4. **Access the application**
- Web UI: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### First Time Setup

The system will automatically:
- Create database tables (via Alembic migrations)
- Seed sample gates and toll rates
- Download YOLOv8 model
- Initialize EasyOCR

## 📋 Usage

### Web Interface

1. Open http://localhost:8000
2. Select a gate from the dropdown
3. Click "Start Camera" to begin capturing
4. View live detections and toll events in real-time

### RTSP Camera Integration

Capture frames from RTSP cameras:

```powershell
# From within the container or after installing dependencies
python scripts/capture_rtsp.py --rtsp-url rtsp://camera_ip:port/stream --gate-code GATE_KA01
```

### REST API Examples

**Submit a frame for detection:**
```powershell
curl -X POST "http://localhost:8000/api/v1/plates/detect" `
  -F "gate_code=GATE_KA01" `
  -F "file=@frame.jpg"
```

**Get trips for a plate:**
```powershell
curl "http://localhost:8000/api/v1/tolls/trips?plate=KA01AB1234"
```

**Calculate toll fare:**
```powershell
curl -X POST "http://localhost:8000/api/v1/tolls/calculate" `
  -H "Content-Type: application/json" `
  -d '{\"entry_gate_id\": 1, \"exit_gate_id\": 2, \"vehicle_type\": \"CAR\"}'
```

**Get daily summary:**
```powershell
curl "http://localhost:8000/api/v1/tolls/summary/daily?date=2025-01-15"
```

## 🛠️ Development

### Local Development (without Docker)

1. **Install Python dependencies**
```powershell
cd backend
pip install -r requirements.txt
```

2. **Set up MariaDB and Redis locally**
```powershell
# Install MariaDB 10.11+ and Redis
# Update .env with local connection strings
```

3. **Run migrations**
```powershell
alembic upgrade head
```

4. **Start FastAPI server**
```powershell
cd backend
$env:PYTHONPATH="."
uvicorn app.main:app --reload
```

5. **Start Celery worker (separate terminal)**
```powershell
cd backend
$env:PYTHONPATH="."
celery -A app.anpr.worker.celery_app worker --loglevel=info --pool=solo
```

### Running Tests

```powershell
cd backend
pytest tests/ -v --cov=app --cov-report=html
```

### Database Management

**Create new migration:**
```powershell
alembic revision --autogenerate -m "description"
```

**Apply migrations:**
```powershell
alembic upgrade head
```

**Rollback migration:**
```powershell
alembic downgrade -1
```

## 🎛️ Configuration

Key environment variables in `.env`:

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | MariaDB connection string | `mysql+pymysql://tolluser:tollpass123@db:3306/toll_system` |
| `REDIS_URL` | Redis connection string | `redis://redis:6379/0` |
| `YOLO_CONFIDENCE_THRESHOLD` | Minimum YOLO confidence | `0.5` |
| `OCR_CONFIDENCE_THRESHOLD` | Minimum OCR confidence | `0.6` |
| `DEDUPE_SECONDS` | Deduplication window | `300` |
| `TRIP_MAX_HOURS` | Max trip duration | `24` |
| `CAR_RATE_PER_KM` | Car toll rate per km | `2.5` |
| `TRUCK_RATE_PER_KM` | Truck toll rate per km | `5.0` |

## 📊 Database Schema

**Main Tables:**
- `gates` - Toll plaza/gate information
- `distances` - Distance matrix between gates
- `toll_rates` - Vehicle type-based rates
- `vehicles` - Vehicle registry
- `observations` - Individual plate detections
- `trips` - Entry/exit journey records
- `audit_logs` - System audit trail

## 🎨 Customization

### Training Custom YOLO Model

For better accuracy on your specific setup:

1. Prepare dataset in YOLO format (images + labels)
2. Use the training script:

```powershell
python scripts/train_yolo.py `
  --data dataset/data.yaml `
  --epochs 100 `
  --imgsz 640 `
  --device 0
```

3. Update `YOLO_MODEL_PATH` in `.env`

### Adding New Gates

```powershell
curl -X POST "http://localhost:8000/api/v1/gates/" `
  -H "Content-Type: application/json" `
  -d '{\"code\": \"GATE_TN01\", \"name\": \"Chennai Entry\", \"latitude\": 13.0827, \"longitude\": 80.2707}'
```

### Adding Routes (Distances)

Use the API or insert directly into `distances` table.

## 🔒 Security & Privacy

**Important Considerations:**

1. **HTTPS**: Use HTTPS in production (configure reverse proxy like Nginx)
2. **Authentication**: Implement API authentication for production
3. **Privacy Compliance**: 
   - Ensure compliance with local data protection laws
   - Obtain proper consent for camera surveillance
   - Implement data retention policies
   - Anonymize/delete old plate images
4. **Rate Limiting**: Add rate limiting to prevent abuse
5. **Input Validation**: All inputs are validated via Pydantic

## 🐛 Troubleshooting

**Camera not detected:**
- Check browser permissions
- Ensure HTTPS for production (cameras require secure context)

**No detections:**
- Verify YOLO model downloaded (`yolov8n.pt`)
- Check logs: `docker-compose logs worker`
- Adjust confidence thresholds in `.env`

**Database connection error:**
- Wait for database to fully initialize (check with `docker-compose logs db`)
- Verify credentials in `.env`

**High CPU usage:**
- Reduce `FRAME_SKIP` value
- Limit concurrent workers
- Use GPU-enabled worker image (requires NVIDIA Docker)

## 🧪 Testing

The system includes comprehensive tests:

- **Unit Tests**: ANPR utils, CRUD operations
- **Integration Tests**: Trip logic, fare calculation
- **Mock Tests**: Detector with sample images

Run specific test suites:
```powershell
pytest tests/test_anpr_utils.py -v
pytest tests/test_crud.py -v
pytest tests/test_toll_logic.py -v
```

## 📈 Performance

**Benchmarks (YOLOv8n on CPU):**
- Frame processing: ~200-500ms per frame
- Detection throughput: 2-5 FPS per worker
- Database write: <10ms per observation

**Scaling:**
- Add more Celery workers: `docker-compose up --scale worker=4`
- Use GPU for 10x faster inference
- Implement frame buffering for high-traffic gates

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new features
4. Submit a pull request

## 📝 License

This project is for educational/demonstration purposes. Ensure compliance with local laws before deployment.

## 🙏 Acknowledgments

- **Ultralytics YOLOv8**: Object detection framework
- **EasyOCR**: OCR library
- **FastAPI**: Modern Python web framework
- **Celery**: Distributed task queue

## 📞 Support

For issues and questions:
- Open a GitHub issue
- Check existing documentation
- Review API docs at `/docs`

## 🗺️ Roadmap

- [ ] Multi-language OCR support
- [ ] Monthly pass/subscription management
- [ ] Advanced fraud detection
- [ ] Mobile app integration
- [ ] Real-time analytics dashboard
- [ ] Automated billing/invoicing
- [ ] Vehicle classification (beyond plate)
- [ ] Weather-aware detection tuning

---

**Built with ❤️ using Python, FastAPI, YOLOv8, and EasyOCR**
