# Heart Rate Monitoring System - Backend

## Unified Backend Execution

To run the complete backend system with a single command:

```bash
python run_backend.py
```

This will start all backend services:
- **FastAPI Web Server** (automatically finds available port, typically 8001+)
- **UDP Data Processor** (port 5006)
- **Alert Monitoring System**
- **Database Services**

## API Endpoints

- `GET /live` - Get live heart rate data
- `GET /summary` - Get comprehensive health summary
- `POST /upload` - Upload single or batch heart rate data via HTTP
- `GET /report` - Generate and download the latest text report

### Upload payload examples

Single record:

```json
{
	"bpm": 72,
	"classification": "Normal",
	"stress_level": "Normal",
	"cardiac_workload": "Normal"
}
```

Batch records:

```json
{
	"data": [
		{"bpm": 72},
		{"bpm": 75},
		{"bpm": 110}
	]
}
```

The web server will automatically find an available port if the default ports are in use.

## Dependencies

Install required packages:
```bash
pip install -r requirements.txt
```

## Architecture

The backend consists of:
- `api.py` - FastAPI web endpoints
- `processor.py` - UDP listener and PPG processing
- `analytics.py` - Heart rate analysis algorithms
- `database.py` - SQLite database operations
- `alerts.py` - Alert monitoring system
- `main.py` - Unified orchestrator

## Development

For development, you can run individual components or use the unified launcher.</content>
<parameter name="filePath">e:\420\README_backend.md