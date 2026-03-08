"""
Configuration and constants for the AI Report Generator
"""

import os
from typing import Dict, Any

# API Configuration
API_KEY_ENV_VAR = 'GEMINI_API_KEY'
GEMINI_MODEL = 'models/gemini-flash-latest'

# Report Structure Constants
REPORT_SECTIONS = [
    "Executive Summary",
    "Simple Explanation",
    "Key Findings",
    "Recommendations",
    "Technical Analysis",
    "Trend Analysis",
    "Clinical Interpretation",
    "Actionable Recommendations"
]

# Token Limits for Free Tier Optimization
SECTION_TOKEN_LIMITS = {
    "Executive Summary": 300,
    "Simple Explanation": 800,
    "Key Findings": 500,
    "Recommendations": 600,
    "Technical Analysis": 1500,
    "Trend Analysis": 800,
    "Clinical Interpretation": 1000,
    "Actionable Recommendations": 1000
}

# PDF Configuration
PDF_TITLE = "Heart Rate Analysis Report"
PDF_FONT_FAMILY = "Arial"
PDF_TITLE_SIZE = 16
PDF_SECTION_SIZE = 12
PDF_CONTENT_SIZE = 10
PDF_SMALL_SIZE = 9
PDF_DISCLAIMER_SIZE = 8

# Disclaimer Text
DISCLAIMER_TEXT = (
    "DISCLAIMER: This report is for informational purposes only and should not replace professional medical advice. "
    "Please consult with a healthcare provider for medical concerns."
)

def get_api_key() -> str:
    """Get Gemini API key from environment variables"""
    api_key = os.getenv(API_KEY_ENV_VAR)
    if not api_key:
        raise ValueError(f"{API_KEY_ENV_VAR} not found in environment variables")
    return api_key

def validate_data_structure(data: Dict[str, Any]) -> bool:
    """Validate that the input data has the required structure"""
    required_keys = ['heart_rate_data', 'analysis_metrics', 'temporal_trends']
    for key in required_keys:
        if key not in data:
            return False
    return True