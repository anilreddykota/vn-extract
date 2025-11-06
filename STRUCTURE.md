# Project Structure Summary

This document outlines the complete structure of the Expressway Toll System.

## 📁 Directory Tree

```
vehicle-toll-system/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI app entry point
│   │   ├── config.py                  # Configuration management
│   │   ├── deps.py                    # Dependency injection
│   │   ├── db/
│   │   │   ├── __init__.py
│   │   │   ├── session.py             # Database session/engine
│   │   │   ├── models.py              # SQLAlchemy ORM models
│   │   │   └── crud.py                # CRUD operations
│   │   ├── anpr/
│   │   │   ├── __init__.py
│   │   │   ├── detector.py            # YOLOv8 + EasyOCR detector
│   │   │   ├── worker.py              # Celery tasks
│   │   │   └── utils.py               # Utilities (validation, etc.)
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── gates.py           # Gate management endpoints
│   │   │       ├── plates.py          # Plate detection endpoints
│   │   │       └── tolls.py           # Toll/trip endpoints
│   │   └── schemas/
│   │       └── __init__.py            # Pydantic schemas
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py                # Test fixtures
│   │   ├── test_anpr_utils.py         # ANPR utility tests
│   │   ├── test_crud.py               # Database CRUD tests
│   │   └── test_toll_logic.py         # Business logic tests
│   └── requirements.txt               # Python dependencies
├── frontend/
│   ├── templates/
│   │   └── index.html                 # Main UI template
│   └── static/
│       └── js/
│           └── live.js                # Frontend JavaScript
├── docker/
│   ├── web.dockerfile                 # FastAPI web app image
│   ├── worker.dockerfile              # Celery worker image
│   └── mariadb-init/
│       └── 01-seed.sql                # Database seed data
├── alembic/
│   ├── env.py                         # Alembic environment
│   ├── script.py.mako                 # Migration template
│   └── versions/
│       └── 001_initial_schema.py      # Initial migration
├── scripts/
│   ├── capture_rtsp.py                # RTSP camera capture
│   └── train_yolo.py                  # YOLO training script
├── .github/
│   └── workflows/
│       └── ci.yml                     # GitHub Actions CI
├── uploads/                           # Upload directory
│   └── .gitkeep
├── docker-compose.yml                 # Docker orchestration
├── alembic.ini                        # Alembic config
├── .env.example                       # Environment template
├── .gitignore
├── setup.ps1                          # Windows setup script
└── README.md                          # Documentation
```

## 🔑 Key Components

### Backend (FastAPI)
- **main.py**: FastAPI application with Socket.IO support
- **config.py**: Environment-based configuration using Pydantic
- **models.py**: Database schema (gates, trips, observations, etc.)
- **crud.py**: Database operations (create, read, update)
- **detector.py**: ANPR detection pipeline (YOLOv8 + EasyOCR)
- **worker.py**: Celery background tasks for frame processing

### Frontend
- **index.html**: Responsive web UI with live camera feed
- **live.js**: Socket.IO client for real-time event updates

### Database
- **MariaDB 10.11**: Primary database
- **Redis**: Celery broker + deduplication cache
- **Alembic**: Schema migrations

### Docker Services
- **app**: FastAPI web server (port 8000)
- **worker**: Celery worker for ANPR processing
- **db**: MariaDB database (port 3306)
- **redis**: Redis cache (port 6379)

## 📊 Data Flow

1. **Frame Capture**: Camera → POST /api/v1/plates/detect
2. **Queue Task**: FastAPI → Celery (via Redis)
3. **Detection**: Worker → YOLOv8 detection → EasyOCR
4. **Validation**: Normalize plate → Validate format
5. **Deduplication**: Check Redis cache
6. **Storage**: Create Observation in DB
7. **Trip Logic**: Check for entry/exit → Calculate fare
8. **Event Broadcast**: Socket.IO → Frontend UI

## 🧪 Testing

- **conftest.py**: Test fixtures and database setup
- **test_anpr_utils.py**: Plate validation, normalization, bbox operations
- **test_crud.py**: Database CRUD operations
- **test_toll_logic.py**: Fare calculation, trip state transitions

## 🚀 Deployment

- **docker-compose.yml**: Single-command deployment
- **CI/CD**: GitHub Actions for lint, test, build
- **Environment**: Configurable via .env file

## 📝 API Endpoints

**Gates:**
- GET /api/v1/gates - List all gates
- POST /api/v1/gates - Create gate
- GET /api/v1/gates/{id} - Get gate details

**Plates:**
- POST /api/v1/plates/detect - Submit frame for detection
- GET /api/v1/plates/observations - List observations

**Tolls:**
- GET /api/v1/tolls/trips - List trips
- POST /api/v1/tolls/calculate - Calculate fare
- GET /api/v1/tolls/summary/daily - Daily statistics
- GET /api/v1/tolls/summary/gates - Per-gate statistics

## 🔐 Security Features

- Input validation with Pydantic
- SQL injection prevention (SQLAlchemy ORM)
- CORS configuration
- Environment-based secrets
- Docker network isolation

## 🎯 Next Steps

Refer to README.md for:
- Setup instructions
- Configuration options
- API usage examples
- Troubleshooting guide
