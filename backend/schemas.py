from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field

# ---------------------------------------------------------
# Input Schema for Sensor Reading & Prediction Requests
# ---------------------------------------------------------
class SensorData(BaseModel):
    machine_id: str = Field("M001", description="Machine identifier (e.g. M001)")
    temperature: float = Field(..., description="Temperature sensor reading in °C")
    vibration: float = Field(..., description="Vibration sensor reading")
    current: float = Field(..., description="Electrical current sensor reading in Amperes")

    model_config = {
        "json_schema_extra": {
            "example": {
                "machine_id": "M001",
                "temperature": 80.0,
                "vibration": 5.8,
                "current": 13.2
            }
        }
    }


# ---------------------------------------------------------
# Output Schema for Prediction Endpoint Response
# ---------------------------------------------------------
class PredictionResponse(BaseModel):
    prediction: str
    failure_probability: float
    reading_id: Optional[int] = None
    prediction_id: Optional[int] = None
    alert_id: Optional[int] = None

    model_config = {
        "from_attributes": True
    }


# ---------------------------------------------------------
# Schemas for Machine Entity
# ---------------------------------------------------------
class MachineCreate(BaseModel):
    id: str = Field(..., description="Machine ID e.g. M001")
    name: str = Field(..., description="Machine Name")
    location: Optional[str] = Field(None, description="Installation location")
    status: Optional[str] = Field("ACTIVE", description="Operational status")

class MachineResponse(MachineCreate):
    created_at: datetime

    model_config = {
        "from_attributes": True
    }


# ---------------------------------------------------------
# Schemas for Alert Entity
# ---------------------------------------------------------
class AlertResponse(BaseModel):
    id: int
    prediction_id: int
    machine_id: str
    severity: str
    message: str
    status: str
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
          