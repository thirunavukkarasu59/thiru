# Heart Rate Monitoring Backend - Unified Pipeline Guide

## ✅ YES! You Can Execute Everything in ONE Command

```bash
python run_backend.py
```

Or directly:
```bash
python backend/main.py
```

---

## 🚀 What Happens When You Run It

The unified pipeline automatically initializes and starts all services in the correct order:

```
┌─────────────────────────────────────────────────────────┐
│         UNIFIED BACKEND PIPELINE STARTUP                │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  STEP 1: Initialize Database                           │
│  ├─ Creates SQLite tables if needed                    │
│  └─ ✓ Ready for data storage                           │
│                                                         │
│  STEP 2: Start Alert Monitor                           │
│  ├─ Checks heart rate at 5-second intervals            │
│  ├─ Detects abnormal conditions                        │
│  └─ ✓ Sends Windows notifications                      │
│                                                         │
│  STEP 3: Start Data Pipeline                           │
│  ├─ UDP Listener (port 5006)                          │
│  │  └─ Receives sensor packets from ESP32             │
│  └─ PPG Processor                                      │
│     ├─ Analyzes heart rate patterns                    │
│     ├─ Calculates: HRV, stress level, workload        │
│     └─ Stores results in database                      │
│                                                         │
│  STEP 4: Start FastAPI Server                          │
│  ├─ Finds available port (8001, 8002, etc.)           │
│  ├─ Serves REST API endpoints                          │
│  └─ ✓ Ready for client requests                       │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 📊 System Architecture

### Service Components

| Service | Module | Function | Thread Type |
|---------|--------|----------|-------------|
| **Database** | `database.py` | Data persistence | Main thread |
| **UDP Listener** | `processor.py` | Network receiver | Background daemon |
| **PPG Processor** | `processor.py` | Signal analysis | Background daemon |
| **Alert Monitor** | `alerts.py` | Health watchdog | Background daemon |
| **API Server** | `api.py` | REST endpoints | Main thread (blocking) |

### Data Flow

```
Hardware          Network           Processing         Storage          Client
───────           ───────           ──────────         ────────         ──────
  ESP32     ────→ UDP Listener  ──→  PPG Processor  ──→  Database  ←─  FastAPI
 (Sensor)   (port 5006)          (filters, peaks)   (SQLite)       (JSON responses)
   ↓
 PPG Data
 ECG Data
```

---

## 🌐 API Endpoints Available

Once the backend is running (typically on port 8001):

### 1. Root Health Check
```
GET http://localhost:8001/
```
Returns server status and available endpoints.

### 2. Live Heart Rate Data
```
GET http://localhost:8001/live
```
Returns the most recent heart rate reading:
```json
{
  "bpm": 72,
  "trend": "Stable",
  "stress": "Normal"
}
```

### 3. Health Summary
```
GET http://localhost:8001/summary
```
Returns comprehensive health analysis with multiple factors (RHR, classification, HRV, risk assessment, etc.)

### 4. Interactive Documentation
```
GET http://localhost:8001/docs
```
Opens Swagger UI for testing endpoints directly in browser.

---

## 📋 Step-by-Step Execution

### 1. Install Dependencies (First Time Only)
```bash
pip install -r requirements.txt
```

### 2. Run the Unified Backend
```bash
python run_backend.py
```

### 3. Watch the Startup Sequence
You should see output like:
```
============================================================
  HEART RATE MONITORING BACKEND - INITIALIZING
============================================================

1. Initializing database...
   ✓ Database ready

2. Starting alert monitor...
   ✓ Alert monitor active

3. Starting data pipeline...
   ✓ UDP listener thread started (port 5006)
   ✓ PPG processor thread started

============================================================
  ALL BACKEND SERVICES INITIALIZED SUCCESSFULLY
============================================================

4. Starting FastAPI server...
   ✓ Starting on port 8001

============================================================
  API ENDPOINTS AVAILABLE:
  • Live data:  http://localhost:8001/live
  • Summary:    http://localhost:8001/summary
  • Docs:       http://localhost:8001/docs
============================================================
```

### 4. Test the API
Open a browser and visit:
- http://localhost:8001/live
- http://localhost:8001/summary

Or test with curl:
```bash
curl http://localhost:8001/live
curl http://localhost:8001/summary
```

### 5. Stop the Backend
Press `Ctrl+C` to gracefully shutdown all services.

---

## ⚙️ Configuration Details

### Port Assignment
- **Primary API Port**: 8001
- **Fallback Ports**: 8002, 8003, ... 8010 (if 8001 is in use)
- **UDP Data Port**: 5006 (fixed, receives sensor data)

### Database Location
```
backend/health_data.db
```

### Logging
All service outputs are printed to console for easy debugging.

---

## 🔍 Troubleshooting

### "Address already in use" Error
If you see this, the port is taken. The system will try the next port automatically. Check output for which port was actually used.

### "Failed to bind UDP socket"
Port 5006 might be in use or require elevation. Run as administrator or kill the process using port 5006.

### No data appearing in API
1. Ensure UDP sender (ESP32) is configured to send to `localhost:5006`
2. Check that sensor is connected and sending data
3. Wait a few seconds - data takes time to process

### Services not starting
Check console output for specific error messages. Most common issues:
- Missing dependencies → Run `pip install -r requirements.txt`
- Database permission issues → Delete `backend/health_data.db` and restart
- Python path issues → Run from the root directory (e:\420)

---

## 📦 What Gets Unified

When you run the single command, you're actually executing:

1. ✅ Database initialization (`backend.database.init_db()`)
2. ✅ Alert monitor startup (`backend.alerts.start_alert_monitor()`)
3. ✅ UDP listener (`backend.processor.udp_listener()` as thread)
4. ✅ PPG processor (`backend.processor.process_ppg()` as thread)
5. ✅ FastAPI server (`uvicorn` with `backend.main.fastapi_app`)

All in one orchestrated pipeline with proper error handling and initialization order!

---

## 🎯 Key Features

✓ **Single Command Execution** - No need to run multiple terminals
✓ **Automatic Port Management** - Finds available ports automatically  
✓ **Background Threading** - Listener & processor run in background
✓ **Graceful Shutdown** - Ctrl+C stops everything cleanly
✓ **Real-time Data** - Live API endpoints with current data
✓ **Health Alerts** - Automatic notifications for abnormal readings
✓ **Comprehensive Analysis** - HRV, stress, risk assessment, and more

---

## 📝 Notes

- The `run_backend.py` file is just a wrapper that imports and calls `backend/main.py`
- All services are orchestrated in `backend/main.py` in the `start_backend()` function
- Daemon threads ensure backend shuts down properly when main process exits
- Database is automatically initialized if it doesn't exist
- Errors are logged to console for quick debugging

**You're all set! Just run: `python run_backend.py`** 🚀
