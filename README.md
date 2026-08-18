# 🛠️ AI Predictive Maintenance System

An end-to-end **AI-powered Predictive Maintenance System** that monitors industrial machinery sensor metrics in real-time, predicts equipment failure risks using Machine Learning, and persists telemetry logs, model inferences, and automated alerts into a **PostgreSQL** database via a **FastAPI** backend.

---

## 📌 Problem Statement

Unplanned equipment downtime costs industrial manufacturing facilities billions annually. Traditional maintenance operates reactively (fixing after breakdown) or on fixed schedules (wasteful maintenance). 

This project solves this by leveraging **predictive maintenance**: evaluating real-time operational sensor telemetry (**Temperature**, **Vibration**, **Current**) to forecast failure probabilities *before* breakdowns occur, allowing engineers to intervene proactively.

---

## ✨ Key Features

- **Real-Time ML Inference**: Evaluates sensor telemetry against a pre-trained `RandomForestClassifier` to determine machine state (`Normal` vs. `Failure Risk`).
- **Probabilistic Risk Scoring**: Returns exact failure probability percentages alongside binary predictions.
- **Automated Alert System**: Automatically triggers and persists critical failure alerts when risk thresholds are met.
- **Relational Data Persistence**: Stores all machines, time-series sensor readings, predictions, and alerts in a normalized **PostgreSQL** database using **SQLAlchemy ORM**.
- **Input Schema Validation**: Enforces strict data type validation using **Pydantic**.
- **Interactive Web Interface & Auto Docs**: Built-in HTML web dashboard and auto-generated Swagger UI (`/docs`) & ReDoc (`/redoc`).

---

## 🏗️ System Architecture & Data Flow

```text
┌─────────────────┐       ┌─────────────────┐       ┌──────────────────────┐
│  Sensor Source  │ ──1──>│  FastAPI Server │ ──2──>│ Trained ML Model     │
│   (Web / API)   │       │ (Pydantic Sync) │       │ (ml/model.pkl)       │
└─────────────────┘       └─────────────────┘       └──────────────────────┘
                                   │                           │
                                   3 (Persist Telemetry        4 (Infer Risk &
                                      & Inferences)               Probability)
                                   ▼                           │
                          ┌─────────────────┐                  │
                          │ PostgreSQL DB   │ <────────────────┘
                          │ (SQLAlchemy ORM)│ (Trigger Alert if Risk)
                          └─────────────────┘
```

---

## 🛠️ Technology Stack

| Layer | Technologies Used |
| :--- | :--- |
| **Machine Learning** | Python, Scikit-Learn (`RandomForestClassifier`), Pandas, Joblib |
| **Backend API** | Python, FastAPI, Uvicorn |
| **Data Validation** | Pydantic v2 |
| **Database & ORM** | PostgreSQL, SQLAlchemy ORM, Psycopg2 |
| **Frontend / Testing** | Embedded HTML/CSS/JS Interface, Swagger UI (`/docs`) |

---

## 🤖 Machine Learning Approach

- **Input Features**: 
  - `temperature` (°C)
  - `vibration` (g-force / level)
  - `current` (Amperes)
- **Target Variable**: `failure` (0 = Normal Operation, 1 = Failure Risk)
- **Algorithm**: `RandomForestClassifier` chosen for multi-feature decision boundary accuracy and low latency inference.
- **Model Storage**: Pre-trained model serialized to `ml/model.pkl` via `joblib`, loaded directly into memory at backend startup.

---

## 🗄️ Database Schema

```mermaid
erDiagram
    MACHINES ||--o{ SENSOR_READINGS : "generates"
    SENSOR_READINGS ||--o| PREDICTIONS : "evaluated by ML"
    PREDICTIONS ||--o| ALERTS : "triggers (if risk)"
    MACHINES ||--o{ ALERTS : "has"

    MACHINES {
        string id PK "e.g. M001"
        string name
        string location
        string status
        timestamp created_at
    }

    SENSOR_READINGS {
        bigint id PK
        string machine_id FK
        double temperature
        double vibration
        double current
        timestamp timestamp
    }

    PREDICTIONS {
        bigint id PK
        bigint reading_id FK
        string prediction_result
        double failure_probability
        timestamp created_at
    }

    ALERTS {
        bigint id PK
        bigint prediction_id FK
        string machine_id FK
        string severity
        string message
        string status
        timestamp created_at
    }
```

---

## 🔌 API Endpoints Summary

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/` | Serves the interactive Web Testing Dashboard |
| `GET` | `/health` | Health check endpoint returning `{"status": "ok"}` |
| `POST`| `/predict` | Evaluates sensor readings, returns ML prediction, & stores DB records |
| `GET` | `/alerts` | Fetches all active & historical failure alerts |
| `GET` | `/machines` | Fetches registered machines stored in PostgreSQL |

---

## 🚀 Installation & Setup Guide

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/AI-Predictive-Maintenance.git
cd AI-Predictive-Maintenance
```

### 2. Set Up Virtual Environment & Dependencies
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
```

### 3. Configure Environment Variables
Set your PostgreSQL connection URL:
```bash
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/predictive_maintenance"
```

### 4. Run the FastAPI Server
```bash
cd backend
uvicorn main:app --reload
```

---

## 🧪 Example API Request & Response

### Request (`POST /predict`)
```bash
curl -X POST "http://127.0.0.1:8000/predict" \
     -H "Content-Type: application/json" \
     -d '{
           "machine_id": "M001",
           "temperature": 80.0,
           "vibration": 5.8,
           "current": 13.2
         }'
```

### Response
```json
{
  "prediction": "Failure Risk",
  "failure_probability": 1.0,
  "reading_id": 1,
  "prediction_id": 1,
  "alert_id": 1
}
```

---

## 🔮 Future Improvements

- **Streaming Telemetry**: Integrate Apache Kafka / MQTT for high-frequency IoT streaming.
- **Time-Series ML**: Train LSTM / XGBoost models on temporal sequence windows.
- **Dockerization**: Containerize FastAPI & PostgreSQL with Docker Compose.
- **Notification Services**: Send Slack / Email webhooks on `CRITICAL` alerts.
