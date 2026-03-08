"""
Heart Rate Report Generation Module

This module provides AI-powered generation of comprehensive heart rate analysis reports
using the Google Gemini API. The reports follow a structured framework ensuring
consistency and quality across all generated documents.

Main Components:
- HeartRateReportGenerator: Main orchestrator class
- ReportSectionsGenerator: Handles individual section generation
- PDFReportExporter: Manages PDF export functionality
- config: Configuration constants and API setup
- utils: Helper functions for data processing

Usage:
    from backend.report.report_generator import HeartRateReportGenerator

    generator = HeartRateReportGenerator()
    generator.generate_full_report(heart_rate_data)
    generator.export_to_pdf("report.pdf")
"""

from .report_generator import HeartRateReportGenerator
from .config import get_api_key, validate_data_structure
from .utils import generate_report_from_database, process_raw_heart_rate_data, validate_report_data

__all__ = [
    'HeartRateReportGenerator',
    'get_api_key',
    'validate_data_structure',
    'generate_report_from_database',
    'process_raw_heart_rate_data',
    'validate_report_data'
]