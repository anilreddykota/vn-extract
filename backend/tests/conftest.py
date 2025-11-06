"""Test configuration and fixtures."""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.db.session import Base
from app.db.models import *
from app.config import settings

# Use in-memory SQLite for testing
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="function")
def db_session():
    """Create a test database session."""
    engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def sample_gates(db_session):
    """Create sample gates for testing."""
    from app.db import crud
    
    gate1 = crud.create_gate(db_session, "GATE_TEST1", "Test Gate 1", 12.9716, 77.5946)
    gate2 = crud.create_gate(db_session, "GATE_TEST2", "Test Gate 2", 12.2958, 76.6394)
    
    return gate1, gate2


@pytest.fixture
def sample_distance(db_session, sample_gates):
    """Create sample distance for testing."""
    from app.db import crud
    
    gate1, gate2 = sample_gates
    distance = crud.create_distance(db_session, gate1.id, gate2.id, 150.0)
    
    return distance


@pytest.fixture
def sample_toll_rates(db_session):
    """Create sample toll rates for testing."""
    from app.db import crud
    from app.db.models import VehicleType
    
    rates = []
    rates.append(crud.create_toll_rate(db_session, "Car Rate", VehicleType.CAR, 2.5))
    rates.append(crud.create_toll_rate(db_session, "Truck Rate", VehicleType.TRUCK, 5.0))
    
    return rates
