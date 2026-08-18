import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# ---------------------------------------------------------
# PostgreSQL Database Connection Configuration
# ---------------------------------------------------------
DEFAULT_POSTGRES_URL = "postgresql://postgres:postgres@localhost:5432/predictive_maintenance"
DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_POSTGRES_URL)

# Strict PostgreSQL Engine Initialization (No fallback)
try:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
except Exception as e:
    raise RuntimeError(
        f"Failed to initialize PostgreSQL engine with DATABASE_URL='{DATABASE_URL}'. "
        f"Error details: {e}"
    )

# Session factory for database sessions
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Declarative Base for ORM models
Base = declarative_base()


# Dependency to yield database session per HTTP request
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
