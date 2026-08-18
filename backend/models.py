from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Integer, BigInteger, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from database import Base

# BigInteger for PostgreSQL with Integer variant for SQLite auto-increment compatibility
PrimaryKeyBigInt = BigInteger().with_variant(Integer, "sqlite")

# ---------------------------------------------------------
# 1. Machine Model
# Table: machines
# Represents physical monitored equipment (e.g., M001, M002)
# ---------------------------------------------------------
class Machine(Base):
    __tablename__ = "machines"

    id = Column(String(50), primary_key=True, index=True)  # e.g., "M001"
    name = Column(String(100), nullable=False)
    location = Column(String(100), nullable=True)
    status = Column(String(20), default="ACTIVE")
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # ORM Relationships
    readings = relationship("SensorReading", back_populates="machine", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="machine", cascade="all, delete-orphan")


# ---------------------------------------------------------
# 2. SensorReading Model
# Table: sensor_readings
# Stores time-series telemetry data captured by IoT sensors
# ---------------------------------------------------------
class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(PrimaryKeyBigInt, primary_key=True, index=True, autoincrement=True)
    machine_id = Column(String(50), ForeignKey("machines.id", ondelete="CASCADE"), nullable=False)
    temperature = Column(Float, nullable=False)
    vibration = Column(Float, nullable=False)
    current = Column(Float, nullable=False)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # ORM Relationships
    machine = relationship("Machine", back_populates="readings")
    prediction = relationship("Prediction", back_populates="reading", uselist=False, cascade="all, delete-orphan")


# ---------------------------------------------------------
# 3. Prediction Model
# Table: predictions
# Stores ML model inference outputs for a sensor reading
# ---------------------------------------------------------
class Prediction(Base):
    __tablename__ = "predictions"

    id = Column(PrimaryKeyBigInt, primary_key=True, index=True, autoincrement=True)
    reading_id = Column(PrimaryKeyBigInt, ForeignKey("sensor_readings.id", ondelete="CASCADE"), nullable=False, unique=True)
    prediction_result = Column(String(30), nullable=False)  # "Failure Risk" or "Normal"
    failure_probability = Column(Float, nullable=False)    # e.g., 0.87
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # ORM Relationships
    reading = relationship("SensorReading", back_populates="prediction")
    alert = relationship("Alert", back_populates="prediction", uselist=False, cascade="all, delete-orphan")


# ---------------------------------------------------------
# 4. Alert Model
# Table: alerts
# Stores automated alerts triggered when failure risk is detected
# ---------------------------------------------------------
class Alert(Base):
    __tablename__ = "alerts"

    id = Column(PrimaryKeyBigInt, primary_key=True, index=True, autoincrement=True)
    prediction_id = Column(PrimaryKeyBigInt, ForeignKey("predictions.id", ondelete="CASCADE"), nullable=False, unique=True)
    machine_id = Column(String(50), ForeignKey("machines.id", ondelete="CASCADE"), nullable=False)
    severity = Column(String(20), nullable=False)  # "CRITICAL", "WARNING"
    message = Column(Text, nullable=False)
    status = Column(String(20), default="OPEN")   # "OPEN", "RESOLVED"
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # ORM Relationships
    prediction = relationship("Prediction", back_populates="alert")
    machine = relationship("Machine", back_populates="alerts")
