"""
Utility functions for heart rate report generation
"""

from datetime import datetime
from typing import Dict, Any, List, Optional
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analytics import calculate_hrv, get_valid_rhr, assess_cardiovascular_risk, detect_stress_level
from database import fetch_recent_data

def generate_report_from_database(user_id: str = None, days: int = 7, output_path: str = "heart_rate_report.pdf"):
    """
    Generate report from database records

    Args:
        user_id: User ID (if applicable)
        days: Number of days to include
        output_path: Output PDF file path
    """
    # Fetch data from database
    try:
        raw_data = fetch_recent_data(days=days)

        # Process data into required format
        if raw_data:
            # Calculate metrics
            bpm_values = [d['bpm'] for d in raw_data if 'bpm' in d]

            analysis_data = {
                "user_id": user_id or "unknown",
                "analysis_period": {
                    "start_date": datetime.now().isoformat(),
                    "end_date": datetime.now().isoformat(),
                    "days": days
                },
                "heart_rate_data": {
                    "current_bpm": bpm_values[-1] if bpm_values else "N/A",
                    "average_bpm": sum(bpm_values) / len(bpm_values) if bpm_values else "N/A",
                    "min_bpm": min(bpm_values) if bpm_values else "N/A",
                    "max_bpm": max(bpm_values) if bpm_values else "N/A",
                    "resting_heart_rate": bpm_values[-1] if bpm_values else "N/A",
                    "bpm_history": bpm_values
                },
                "analysis_metrics": {
                    "hrv_rmssd": "Data pending",
                    "stress_level": "Normal",
                    "cardiovascular_risk": "Normal",
                    "heart_rate_classification": "Normal",
                    "autonomic_balance": "Balanced",
                    "cardiac_workload": "Moderate"
                },
                "temporal_trends": {
                    "trend_direction": "Stable",
                    "stability": "Good",
                    "anomalies": []
                }
            }
        else:
            print("No data found in database")
            return None

    except Exception as e:
        print(f"Error fetching data from database: {str(e)}")
        return None

    # Generate report
    from .report_generator import HeartRateReportGenerator
    generator = HeartRateReportGenerator()
    generator.generate_full_report(analysis_data)

    # Export to PDF
    pdf_path = generator.export_to_pdf(output_path)
    return pdf_path

def process_raw_heart_rate_data(raw_data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Process raw heart rate data into the format expected by the report generator

    Args:
        raw_data: List of raw heart rate records

    Returns:
        Processed data dictionary
    """
    if not raw_data:
        return {}

    # Extract BPM values
    bpm_values = [d.get('bpm', 0) for d in raw_data if 'bpm' in d]

    if not bpm_values:
        return {}

    # Calculate basic metrics
    current_bpm = bpm_values[-1]
    average_bpm = sum(bpm_values) / len(bpm_values)
    min_bpm = min(bpm_values)
    max_bpm = max(bpm_values)

    # Calculate resting heart rate (if enough data)
    resting_hr = get_valid_rhr(bpm_values[-20:]) if len(bpm_values) >= 20 else current_bpm

    # Calculate HRV if possible
    hrv_value = None
    if len(raw_data) > 1:
        # Extract timestamps if available
        timestamps = [d.get('timestamp', i) for i, d in enumerate(raw_data)]
        hrv_value = calculate_hrv(timestamps)

    # Assess cardiovascular risk
    risk_assessment = assess_cardiovascular_risk(current_bpm)

    # Detect stress level
    stress_level = detect_stress_level(hrv_value, resting_hr)

    # Determine heart rate classification
    if current_bpm < 60:
        hr_classification = 'Bradycardia'
    elif current_bpm <= 100:
        hr_classification = 'Normal'
    else:
        hr_classification = 'Tachycardia'

    # Package processed data
    processed_data = {
        "user_id": raw_data[0].get('user_id', 'unknown') if raw_data else 'unknown',
        "analysis_period": {
            "start_date": raw_data[0].get('timestamp', datetime.now().isoformat()) if raw_data else datetime.now().isoformat(),
            "end_date": raw_data[-1].get('timestamp', datetime.now().isoformat()) if raw_data else datetime.now().isoformat(),
            "days": len(set(d.get('date', '') for d in raw_data if 'date' in d)) or 1
        },
        "heart_rate_data": {
            "current_bpm": current_bpm,
            "average_bpm": round(average_bpm, 1),
            "min_bpm": min_bpm,
            "max_bpm": max_bpm,
            "resting_heart_rate": resting_hr,
            "bpm_history": bpm_values
        },
        "analysis_metrics": {
            "hrv_rmssd": hrv_value,
            "stress_level": stress_level,
            "cardiovascular_risk": risk_assessment['category'],
            "heart_rate_classification": hr_classification,
            "autonomic_balance": "Balanced" if hrv_value and hrv_value > 0.02 else "Needs Attention",
            "cardiac_workload": "Moderate"
        },
        "temporal_trends": {
            "trend_direction": "Stable",  # Could be enhanced with trend analysis
            "stability": "Good",
            "anomalies": []
        }
    }

    return processed_data

def validate_report_data(data: Dict[str, Any]) -> List[str]:
    """
    Validate report data structure and return list of validation errors

    Args:
        data: Report data to validate

    Returns:
        List of validation error messages
    """
    errors = []

    required_keys = ['heart_rate_data', 'analysis_metrics', 'temporal_trends']
    for key in required_keys:
        if key not in data:
            errors.append(f"Missing required key: {key}")

    # Validate heart_rate_data
    hr_data = data.get('heart_rate_data', {})
    required_hr_keys = ['current_bpm', 'resting_heart_rate', 'average_bpm']
    for key in required_hr_keys:
        if key not in hr_data:
            errors.append(f"Missing heart_rate_data key: {key}")

    # Validate analysis_metrics
    metrics = data.get('analysis_metrics', {})
    required_metric_keys = ['stress_level', 'cardiovascular_risk', 'heart_rate_classification']
    for key in required_metric_keys:
        if key not in metrics:
            errors.append(f"Missing analysis_metrics key: {key}")

    return errors