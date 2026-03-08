import sqlite3
import numpy as np
from datetime import datetime, timedelta

DB_PATH = 'backend/health_data.db'

# HRV Calculation using RMSSD (Root Mean Square of Successive Differences)
def calculate_hrv(peak_times):
    """
    Calculate HRV using RMSSD from peak timestamps.
    peak_times: list of timestamps in milliseconds
    Returns: RMSSD value or None if insufficient data
    """
    if len(peak_times) < 2:
        return None

    # Convert timestamps to intervals (in seconds)
    intervals = np.diff(peak_times) / 1000.0  # Convert ms to seconds

    if len(intervals) < 1:
        return None

    # Calculate RMSSD (Root Mean Square of Successive Differences)
    rmssd = np.sqrt(np.mean(intervals ** 2))
    return rmssd

# RHR Filter - only valid if standard deviation is low (user at rest)
def get_valid_rhr(bpm_history):
    """
    Returns valid resting heart rate only if the last 20 BPM readings
    have low standard deviation (indicating user is at rest).
    bpm_history: list of recent BPM values
    Returns: RHR value or None if not valid
    """
    if len(bpm_history) < 20:
        return None

    recent_bpms = bpm_history[-20:]
    std_dev = np.std(recent_bpms)

    # Threshold for "at rest" - low variability
    if std_dev < 5.0:  # BPM units
        return np.mean(recent_bpms)
    else:
        return None

# Cardiovascular Risk Mapping
RISK_MAPPING = {
    'bradycardia': {
        'range': lambda bpm: bpm < 60,
        'description': 'Bradycardia level suggests potential cardiovascular concerns requiring medical evaluation.'
    },
    'normal': {
        'range': lambda bpm: 60 <= bpm <= 100,
        'description': 'Normal heart rate indicates balanced cardiac function.'
    },
    'tachycardia': {
        'range': lambda bpm: bpm > 100,
        'description': 'Tachycardia level suggests higher cardiovascular risk requiring clinical follow-up.'
    }
}

def assess_cardiovascular_risk(bpm):
    """
    Maps BPM to cardiovascular risk category and description.
    bpm: current BPM value
    Returns: dict with category and description
    """
    for category, info in RISK_MAPPING.items():
        if info['range'](bpm):
            return {
                'category': category,
                'description': info['description']
            }
    return {'category': 'unknown', 'description': 'Unable to assess risk.'}

# Stress Detection Logic
def detect_stress_level(hrv, rhr):
    """
    Detects stress level based on HRV and RHR.
    hrv: HRV value (RMSSD)
    rhr: Resting Heart Rate
    Returns: stress assessment string
    """
    if hrv is None or rhr is None:
        return "Insufficient data for stress assessment"

    # Define thresholds (these may need calibration)
    low_hrv_threshold = 0.02  # RMSSD in seconds (20ms)
    high_rhr_threshold = 80   # BPM

    if hrv < low_hrv_threshold and rhr > high_rhr_threshold:
        return "Elevated Stress Detected"
    elif hrv < low_hrv_threshold:
        return "Low HRV detected - monitor autonomic balance"
    elif rhr > high_rhr_threshold:
        return "Elevated resting heart rate - possible stress indicator"
    else:
        return "Normal stress levels"

def assess_trend(bpm_history):
    """
    Assess temporal trend by comparing last 60 seconds to last 5 minutes.
    bpm_history: list of recent BPM values
    Returns: "Stable", "Increasing", or "Decreasing"
    """
    if len(bpm_history) < 300:  # Need at least 5 minutes of data (assuming 1Hz sampling)
        return "Insufficient data for trend analysis"

    # Last 60 seconds (assuming bpm_history is sampled at 1Hz)
    recent_60s = bpm_history[-60:]
    avg_recent = np.mean(recent_60s)

    # Last 5 minutes (300 seconds)
    recent_5min = bpm_history[-300:]
    avg_5min = np.mean(recent_5min)

    # Compare averages
    diff = avg_recent - avg_5min
    threshold = 2.0  # BPM difference threshold

    if abs(diff) < threshold:
        return "Stable"
    elif diff > threshold:
        return "Increasing"
    else:
        return "Decreasing"

# Legacy functions (keeping for compatibility)
def calculate_hrv_legacy():
    """Legacy HRV calculation using SDRR from database"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT bpm, timestamp FROM heart_rate_logs ORDER BY timestamp DESC LIMIT 100')
    rows = c.fetchall()
    conn.close()
    if len(rows) < 2:
        return None
    # Convert BPM to inter-beat intervals (ms)
    ibi = [60000 / row[0] for row in rows if row[0] > 0]
    if len(ibi) < 2:
        return None
    sdrr = np.std(ibi)
    return sdrr

def assess_risk():
    """Legacy risk assessment"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    since = (datetime.now() - timedelta(hours=24)).isoformat()
    c.execute('SELECT bpm FROM heart_rate_logs WHERE timestamp > ?', (since,))
    bpms = [row[0] for row in c.fetchall()]
    conn.close()
    if not bpms:
        return 'Insufficient data'
    avg_bpm = sum(bpms) / len(bpms)
    if avg_bpm > 100:
        return 'High Risk'
    elif avg_bpm < 60:
        return 'Low Risk'
    else:
        return 'Normal Risk'

def get_training_zone(bpm):
    if bpm < 100:
        return 'Fat Burn'
    elif bpm < 140:
        return 'Aerobic'
    else:
        return 'Anaerobic'
