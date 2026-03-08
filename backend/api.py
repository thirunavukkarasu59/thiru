
# Import FastAPI and related dependencies
from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse
from backend.database import DB_PATH
import sqlite3
import os
import csv
from datetime import datetime
from typing import List, Optional, Union
from pydantic import BaseModel, Field
from backend.analytics import calculate_hrv, calculate_hrv_legacy, assess_risk, get_training_zone, assess_trend
from backend.database import log_data, fetch_recent_data
from backend.report.report_generator import HeartRateReportGenerator

# Endpoint to generate and download a plain text report
app = FastAPI(title="Heart Rate Monitor API", version="1.0.0")

AUTO_REPORT_PATH = os.path.join("backend", "files", "latest_heart_rate_report.pdf")


class UploadRecord(BaseModel):
    bpm: int = Field(..., ge=1, le=240)
    stress_level: Optional[str] = None
    classification: Optional[str] = None
    cardiac_workload: Optional[str] = None


class UploadBatch(BaseModel):
    data: List[UploadRecord]


class UploadFileRequest(BaseModel):
    file_path: str
    bpm_column: Optional[str] = "hr_bpm"


def _classify_bpm(bpm: int) -> str:
    if bpm < 60:
        return "Bradycardia"
    if bpm <= 100:
        return "Normal"
    return "Tachycardia"


def _workload_for_bpm(bpm: int) -> str:
    if bpm > 100:
        return "Increased"
    if bpm < 60:
        return "Low"
    return "Normal"


def _format_timestamp(timestamp_value: str) -> str:
    try:
        numeric_timestamp = float(timestamp_value)
        return datetime.fromtimestamp(numeric_timestamp).strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        pass

    try:
        return datetime.fromisoformat(str(timestamp_value)).strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        return str(timestamp_value)


def _derive_trend_direction(bpm_history: List[int]) -> str:
    if len(bpm_history) < 2:
        return "Stable"

    analytical_trend = assess_trend(bpm_history)
    if analytical_trend and analytical_trend != "Insufficient data for trend analysis":
        return analytical_trend

    difference = bpm_history[-1] - bpm_history[0]
    if abs(difference) < 3:
        return "Stable"
    return "Increasing" if difference > 0 else "Decreasing"


def _build_report_payload_from_db(days: int = 7) -> Optional[dict]:
    records = fetch_recent_data(days=days)
    if not records:
        return None

    chronological_records = list(reversed(records))
    bpm_history = [int(item["bpm"]) for item in chronological_records if item.get("bpm") is not None]
    if not bpm_history:
        return None

    latest_record = records[0]
    current_bpm = int(latest_record["bpm"])
    average_bpm = round(sum(bpm_history) / len(bpm_history), 1)
    min_bpm = min(bpm_history)
    max_bpm = max(bpm_history)
    resting_window = bpm_history[-20:] if len(bpm_history) >= 20 else bpm_history
    resting_heart_rate = round(sum(resting_window) / len(resting_window), 1)

    hrv_value = calculate_hrv_legacy()
    risk_value = assess_risk() or "Unknown"
    trend_direction = _derive_trend_direction(bpm_history)
    stability = "Good" if (max_bpm - min_bpm) <= 10 else "Variable"

    payload = {
        "user_id": "http_upload_user",
        "analysis_period": {
            "start_date": chronological_records[0]["timestamp"],
            "end_date": chronological_records[-1]["timestamp"]
        },
        "heart_rate_data": {
            "current_bpm": current_bpm,
            "resting_heart_rate": resting_heart_rate,
            "average_bpm": average_bpm,
            "min_bpm": min_bpm,
            "max_bpm": max_bpm,
            "bpm_history": bpm_history,
        },
        "analysis_metrics": {
            "hrv_rmssd": round(float(hrv_value), 4) if hrv_value is not None else "Data pending",
            "stress_level": latest_record.get("stress_level", "Unknown"),
            "cardiovascular_risk": risk_value,
            "heart_rate_classification": latest_record.get("classification", _classify_bpm(current_bpm)),
            "autonomic_balance": "Balanced" if hrv_value and hrv_value > 30 else "Needs Attention",
            "cardiac_workload": latest_record.get("cardiac_workload", _workload_for_bpm(current_bpm)),
        },
        "temporal_trends": {
            "trend_direction": trend_direction,
            "stability": stability,
            "anomalies": [],
        },
    }
    return payload


def _generate_pdf_report() -> str:
    report_payload = _build_report_payload_from_db(days=7)
    if not report_payload:
        raise ValueError("No data available to generate report")

    output_directory = os.path.dirname(AUTO_REPORT_PATH)
    if output_directory:
        os.makedirs(output_directory, exist_ok=True)

    generator = HeartRateReportGenerator()
    generator.generate_full_report(report_payload)
    return generator.export_to_pdf(AUTO_REPORT_PATH)


def _ingest_records(records: List[UploadRecord]) -> dict:
    if not records:
        return {"error": "No records provided"}

    for record in records:
        classification = record.classification or _classify_bpm(record.bpm)
        stress = record.stress_level or "Unknown"
        workload = record.cardiac_workload or _workload_for_bpm(record.bpm)
        log_data(record.bpm, classification, stress, workload)

    report_generated = False
    report_error = None
    try:
        _generate_pdf_report()
        report_generated = True
    except Exception as exc:
        report_error = str(exc)

    return {
        "status": "success",
        "records_received": len(records),
        "report_generation": {
            "triggered": True,
            "generated": report_generated,
            "path": AUTO_REPORT_PATH,
            "error": report_error
        },
        "next": {
            "live": "/live",
            "summary": "/summary",
            "report": "/report",
            "report_pdf": "/report/pdf"
        }
    }


def _load_records_from_csv(file_path: str, preferred_bpm_column: Optional[str] = "hr_bpm") -> List[UploadRecord]:
    if not os.path.exists(file_path):
        raise ValueError(f"File not found: {file_path}")

    if not os.path.isfile(file_path):
        raise ValueError(f"Path is not a file: {file_path}")

    with open(file_path, "r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if not reader.fieldnames:
            raise ValueError("CSV file has no header")

        lowered_columns = {column.lower(): column for column in reader.fieldnames}
        candidate_columns = [
            preferred_bpm_column,
            "hr_bpm",
            "bpm",
            "heart_rate",
            "heart_rate_bpm",
        ]

        selected_column = None
        for candidate in candidate_columns:
            if candidate and candidate.lower() in lowered_columns:
                selected_column = lowered_columns[candidate.lower()]
                break

        if selected_column is None:
            raise ValueError(
                f"Could not find BPM column. Available columns: {reader.fieldnames}"
            )

        records: List[UploadRecord] = []
        for row in reader:
            raw_bpm = row.get(selected_column)
            if raw_bpm is None or str(raw_bpm).strip() == "":
                continue
            try:
                bpm_value = int(float(raw_bpm))
            except (TypeError, ValueError):
                continue

            if 1 <= bpm_value <= 240:
                records.append(UploadRecord(bpm=bpm_value))

    if not records:
        raise ValueError("No valid BPM rows found in file")

    return records

# Endpoint to generate and download a plain text report
@app.get('/report')
def download_report():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT bpm, classification, stress_level, cardiac_workload, timestamp FROM heart_rate_logs ORDER BY timestamp DESC LIMIT 1')
    row = c.fetchone()
    conn.close()
    if not row:
        return JSONResponse(content={"error": "No data available"}, status_code=404)
    bpm, classification, stress, workload, timestamp = row
    # Try to fetch peak_times for HRV calculation if available
    hrv_str = "HRV data unavailable"
    try:
        conn2 = sqlite3.connect(DB_PATH)
        c2 = conn2.cursor()
        # Try to fetch last 20 timestamps as a proxy for peak_times
        c2.execute('SELECT timestamp FROM heart_rate_logs ORDER BY timestamp DESC LIMIT 20')
        peak_times = [row[0] for row in c2.fetchall()]
        conn2.close()
        if len(peak_times) > 1:
            from backend.analytics import calculate_hrv
            hrv = calculate_hrv(peak_times)
            hrv_str = f"HRV (SDRR): {hrv:.2f} ms"
    except Exception:
        pass
    risk = assess_risk() or 'Unknown'
    zone = get_training_zone(bpm) if bpm else 'Unknown'
    dt = _format_timestamp(timestamp)
    report_content = f"""
HEART RATE MONITORING REPORT\n\nDate: {dt}\n\nResting Heart Rate: {bpm} BPM\nClassification: {classification}\nStress Level: {stress}\nCardiac Workload: {workload}\nHeart Rate Zone: {zone}\n{hrv_str}\nCardiovascular Risk: {risk}\n"""
    report_path = "latest_report.txt"
    with open(report_path, "w") as f:
        f.write(report_content)
    return FileResponse(report_path, media_type="text/plain", filename="HeartRateReport.txt")


# POST endpoint to upload heart rate data for testing
@app.post('/upload')
def upload_data(payload: Union[UploadRecord, UploadBatch, List[UploadRecord]]):
    """Accepts single or batch heart rate data in JSON and inserts into the database."""
    if isinstance(payload, UploadRecord):
        records = [payload]
    elif isinstance(payload, list):
        records = payload
    else:
        records = payload.data

    try:
        return _ingest_records(records)
    except Exception as exc:
        return JSONResponse(content={"error": str(exc)}, status_code=400)


@app.post('/upload/file')
def upload_data_from_file(payload: UploadFileRequest):
    """Accepts a CSV file path, loads BPM values, stores them, and triggers report generation."""
    resolved_path = payload.file_path
    if not os.path.isabs(resolved_path):
        resolved_path = os.path.abspath(resolved_path)

    try:
        records = _load_records_from_csv(resolved_path, payload.bpm_column)
        result = _ingest_records(records)
        if "error" in result:
            return JSONResponse(content=result, status_code=400)
        result["source"] = {
            "type": "file",
            "path": resolved_path,
            "bpm_column": payload.bpm_column,
        }
        return result
    except Exception as exc:
        return JSONResponse(content={"error": str(exc)}, status_code=400)


@app.get('/report/pdf')
def download_pdf_report():
    if not os.path.exists(AUTO_REPORT_PATH):
        try:
            _generate_pdf_report()
        except Exception as exc:
            return JSONResponse(content={"error": f"PDF report not available: {exc}"}, status_code=404)

    return FileResponse(
        AUTO_REPORT_PATH,
        media_type="application/pdf",
        filename="HeartRateReport.pdf"
    )

@app.get('/')
def root():
    """Health check and API info"""
    return {
        'status': 'running',
        'message': 'Heart Rate Monitoring Backend API',
        'endpoints': {
            'live': '/live - Get latest heart rate data',
            'summary': '/summary - Get health analysis summary',
            'upload': '/upload - Upload heart rate data and auto-generate PDF report',
            'upload_file': '/upload/file - Upload CSV file path and auto-ingest BPM data',
            'report': '/report - Download latest text report',
            'report_pdf': '/report/pdf - Download latest auto-generated PDF report',
            'docs': '/docs - Interactive API documentation'
        }
    }

@app.get('/live')
def get_live():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT bpm, stress_level FROM heart_rate_logs ORDER BY timestamp DESC LIMIT 5')
    rows = c.fetchall()
    conn.close()
    if not rows:
        return {'bpm': None, 'trend': 'No data', 'stress': 'Unknown'}
    bpms = [row[0] for row in rows]
    stress = rows[0][1]
    trend = 'Stable' if max(bpms) - min(bpms) < 5 else ('Increasing' if bpms[0] > bpms[-1] else 'Decreasing')
    return {'bpm': bpms[0], 'trend': trend, 'stress': stress}

@app.get('/summary')
def get_summary():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT bpm, classification, stress_level, cardiac_workload FROM heart_rate_logs ORDER BY timestamp DESC LIMIT 1')
    row = c.fetchone()
    conn.close()
    if not row:
        return {'output': 'No data available'}
    bpm, classification, stress, workload = row
    hrv = calculate_hrv_legacy()
    risk = assess_risk()
    zone = get_training_zone(bpm)
    output = [
        f'A resting heart rate of {bpm} BPM falls within the normal range, indicating balanced cardiac function.',
        f'The user’s heart rate is in the {classification} range.',
        f'Slightly elevated heart rate suggests mild sympathetic nervous system activity.' if bpm > 80 else 'Heart rate suggests parasympathetic dominance.',
        f'{workload} heart rate indicates {"normal" if workload=="Normal" else "abnormal"} cardiac workload.',
        f'The heart rate is in the {zone} zone.',
        f'HRV (SDRR): {hrv:.2f} ms.' if hrv else 'HRV data insufficient.',
        f'Cardiovascular risk: {risk}.',
        f'Stress level: {stress}.'
    ]
    return {'output': ' '.join(output)}
