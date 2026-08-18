import os
import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from typing import List

# Import Database, ORM Models, and Pydantic Schemas
from database import engine, Base, get_db
from models import Machine, SensorReading, Prediction, Alert
from schemas import SensorData, PredictionResponse, AlertResponse, MachineResponse

# ---------------------------------------------------------
# 1. Initialize Database Tables automatically on Startup
# ---------------------------------------------------------
try:
    Base.metadata.create_all(bind=engine)
    print("PostgreSQL database tables initialized successfully.")
except Exception as e:
    print(f"❌ PostgreSQL Connection Error: Could not create database tables on startup. Details: {e}")
    print("💡 Please verify that PostgreSQL is running and DATABASE_URL is properly configured.")

# ---------------------------------------------------------
# 2. Initialize FastAPI Application
# ---------------------------------------------------------
app = FastAPI(
    title="AI Predictive Maintenance API",
    description="API for predicting machine failure risk and storing telemetry & alerts in PostgreSQL",
    version="2.0.0"
)

# ---------------------------------------------------------
# 3. Load Trained ML Model using Joblib
# ---------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.abspath(os.path.join(BASE_DIR, "..", "ml", "model.pkl"))

model = None
try:
    if os.path.exists(MODEL_PATH):
        model = joblib.load(MODEL_PATH)
        print(f"Model successfully loaded from {MODEL_PATH}")
    else:
        root_path = os.path.abspath(os.path.join(BASE_DIR, "ml", "model.pkl"))
        if os.path.exists(root_path):
            model = joblib.load(root_path)
            print(f"Model loaded from {root_path}")
        else:
            print(f"Warning: Model file not found at {MODEL_PATH}")
except Exception as e:
    print(f"Error loading model: {e}")


# ---------------------------------------------------------
# 4. Root Endpoint - Interactive Web Interface
# ---------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def read_root():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Predictive Maintenance System</title>
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 0; padding: 40px; background-color: #f8fafc; color: #1e293b; }
            .container { max-width: 520px; margin: 0 auto; background: white; padding: 32px; border-radius: 12px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06); }
            h2 { margin-top: 0; color: #0f172a; font-size: 24px; font-weight: 700; }
            p { color: #64748b; font-size: 14px; margin-bottom: 24px; }
            .form-group { margin-bottom: 16px; }
            label { display: block; font-size: 14px; font-weight: 600; margin-bottom: 6px; color: #334155; }
            input { width: 100%; padding: 10px 14px; font-size: 15px; border: 1px solid #cbd5e1; border-radius: 6px; box-sizing: border-box; outline: none; transition: border-color 0.2s; }
            input:focus { border-color: #3b82f6; }
            button { width: 100%; padding: 12px; background-color: #2563eb; color: white; font-size: 15px; font-weight: 600; border: none; border-radius: 6px; cursor: pointer; transition: background-color 0.2s; margin-top: 8px; }
            button:hover { background-color: #1d4ed8; }
            #result { margin-top: 24px; padding: 16px; border-radius: 8px; font-size: 15px; display: none; }
            .failure { background-color: #fef2f2; color: #991b1b; border: 1px solid #fecaca; }
            .normal { background-color: #f0fdf4; color: #166534; border: 1px solid #bbf7d0; }
            .nav-links { margin-top: 24px; font-size: 13px; text-align: center; color: #64748b; }
            .nav-links a { color: #2563eb; text-decoration: none; font-weight: 500; margin: 0 4px; }
            .nav-links a:hover { text-decoration: underline; }
            .db-badge { display: inline-block; background-color: #e2e8f0; color: #334155; font-size: 12px; font-weight: 600; padding: 4px 8px; border-radius: 4px; margin-bottom: 16px; }
        </style>
    </head>
    <body>
        <div class="container">
            <span class="db-badge">🗄️ PostgreSQL Database Integrated</span>
            <h2>AI Predictive Maintenance</h2>
            <p>Enter sensor readings below to predict failure risk and store records in PostgreSQL.</p>
            <form id="predictForm">
                <div class="form-group">
                    <label for="machine">Machine ID</label>
                    <input type="text" id="machine" value="M001" required>
                </div>
                <div class="form-group">
                    <label for="temp">Temperature (°C)</label>
                    <input type="number" step="any" id="temp" value="80" required>
                </div>
                <div class="form-group">
                    <label for="vib">Vibration Level</label>
                    <input type="number" step="any" id="vib" value="5.8" required>
                </div>
                <div class="form-group">
                    <label for="curr">Current (Amperes)</label>
                    <input type="number" step="any" id="curr" value="13.2" required>
                </div>
                <button type="submit">Predict & Save to Database</button>
            </form>
            <div id="result"></div>
            <div class="nav-links">
                Quick Links: 
                <a href="/health" target="_blank">GET /health</a> | 
                <a href="/alerts" target="_blank">GET /alerts</a> | 
                <a href="/docs" target="_blank">Swagger Docs</a>
            </div>
        </div>
        <script>
            document.getElementById('predictForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const resDiv = document.getElementById('result');
                resDiv.style.display = 'none';
                
                const payload = {
                    machine_id: document.getElementById('machine').value,
                    temperature: parseFloat(document.getElementById('temp').value),
                    vibration: parseFloat(document.getElementById('vib').value),
                    current: parseFloat(document.getElementById('curr').value)
                };
                
                try {
                    const res = await fetch('/predict', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(payload)
                    });
                    const data = await res.json();
                    resDiv.style.display = 'block';
                    let alertInfo = data.alert_id ? `<br>🚨 <strong>Alert Triggered (ID: ${data.alert_id})</strong>` : '';
                    
                    if (data.prediction === "Failure Risk") {
                        resDiv.className = 'failure';
                        resDiv.innerHTML = `🚨 <strong>Prediction:</strong> Failure Risk<br>⚠️ <strong>Probability:</strong> ${(data.failure_probability * 100).toFixed(1)}%<br>💾 <strong>Saved in DB:</strong> Reading #${data.reading_id}, Prediction #${data.prediction_id}${alertInfo}`;
                    } else {
                        resDiv.className = 'normal';
                        resDiv.innerHTML = `✅ <strong>Prediction:</strong> Normal Operation<br>📊 <strong>Probability:</strong> ${(data.failure_probability * 100).toFixed(1)}%<br>💾 <strong>Saved in DB:</strong> Reading #${data.reading_id}, Prediction #${data.prediction_id}`;
                    }
                } catch (err) {
                    resDiv.style.display = 'block';
                    resDiv.className = 'failure';
                    resDiv.innerHTML = 'Error connecting to backend: ' + err;
                }
            });
        </script>
    </body>
    </html>
    """


# ---------------------------------------------------------
# 5. GET /health Endpoint
# ---------------------------------------------------------
@app.get("/health")
def health_check():
    """Returns operational status of the API."""
    return {"status": "ok"}


# ---------------------------------------------------------
# 6. POST /predict Endpoint (ML Inference + PostgreSQL Storage)
# ---------------------------------------------------------
@app.post("/predict", response_model=PredictionResponse)
def predict_and_store(data: SensorData, db: Session = Depends(get_db)):
    """
    Accepts sensor readings, predicts failure risk using ML model,
    and automatically stores SensorReading, Prediction, and Alert (if risk) into PostgreSQL.
    """
    if model is None:
        raise HTTPException(
            status_code=500,
            detail="Trained model is not available. Please ensure ml/model.pkl exists."
        )

    try:
        # A. Ensure Machine record exists in database
        machine = db.query(Machine).filter(Machine.id == data.machine_id).first()
        if not machine:
            machine = Machine(
                id=data.machine_id,
                name=f"Machine {data.machine_id}",
                location="Main Factory Floor",
                status="ACTIVE"
            )
            db.add(machine)
            db.commit()
            db.refresh(machine)

        # B. Perform ML Prediction
        input_data = pd.DataFrame([{
            "temperature": data.temperature,
            "vibration": data.vibration,
            "current": data.current
        }])

        raw_prediction = int(model.predict(input_data)[0])
        prediction_label = "Failure Risk" if raw_prediction == 1 else "Normal"

        probabilities = model.predict_proba(input_data)[0]
        if hasattr(model, "classes_") and 1 in model.classes_:
            class_idx = list(model.classes_).index(1)
            failure_probability = float(probabilities[class_idx])
        else:
            failure_probability = float(probabilities[-1])

        # C. Save SensorReading record in PostgreSQL
        sensor_reading = SensorReading(
            machine_id=data.machine_id,
            temperature=data.temperature,
            vibration=data.vibration,
            current=data.current
        )
        db.add(sensor_reading)
        db.commit()
        db.refresh(sensor_reading)

        # D. Save Prediction record in PostgreSQL
        prediction_record = Prediction(
            reading_id=sensor_reading.id,
            prediction_result=prediction_label,
            failure_probability=round(failure_probability, 4)
        )
        db.add(prediction_record)
        db.commit()
        db.refresh(prediction_record)

        # E. Trigger Alert record if prediction indicates Failure Risk
        alert_id = None
        if prediction_label == "Failure Risk":
            alert_record = Alert(
                prediction_id=prediction_record.id,
                machine_id=data.machine_id,
                severity="CRITICAL",
                message=f"High failure risk detected for {data.machine_id}! Probability: {round(failure_probability * 100, 1)}%",
                status="OPEN"
            )
            db.add(alert_record)
            db.commit()
            db.refresh(alert_record)
            alert_id = alert_record.id

        # F. Return response
        return PredictionResponse(
            prediction=prediction_label,
            failure_probability=round(failure_probability, 4),
            reading_id=sensor_reading.id,
            prediction_id=prediction_record.id,
            alert_id=alert_id
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database or prediction error: {str(e)}")


# ---------------------------------------------------------
# 7. Additional Query Endpoints for Verification
# ---------------------------------------------------------
@app.get("/alerts", response_model=List[AlertResponse])
def get_alerts(db: Session = Depends(get_db)):
    """Fetch all generated failure alerts stored in PostgreSQL."""
    return db.query(Alert).order_by(Alert.created_at.desc()).all()

@app.get("/machines", response_model=List[MachineResponse])
def get_machines(db: Session = Depends(get_db)):
    """Fetch all registered machines stored in PostgreSQL."""
    return db.query(Machine).all()
