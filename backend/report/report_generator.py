import os
from dotenv import load_dotenv
# Load .env file for local development
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), '.env'))

"""
AI-Powered Heart Rate Analysis Report Generator
Uses Gemini API (gemini-1.5-flash for free tier token optimization)
Generates comprehensive 5-8 page PDF reports following report_instructions.md
"""

from typing import Dict, Any
from .config import get_api_key, REPORT_SECTIONS, validate_data_structure
from .sections_generator import ReportSectionsGenerator
from .pdf_exporter import PDFReportExporter

class HeartRateReportGenerator:
    """Generates AI-powered heart rate analysis reports using Gemini API"""

    def __init__(self):
        """Initialize the report generator"""
        self.sections_generator = ReportSectionsGenerator()
        self.pdf_exporter = PDFReportExporter()
        self.report_data = {}
        self.sections = {}

    def load_data(self, data_source: Dict[str, Any]) -> None:
        """
        Load heart rate data for analysis

        Args:
            data_source: Dictionary containing heart rate metrics
        """
        if not validate_data_structure(data_source):
            raise ValueError("Invalid data structure provided")

        self.report_data = data_source
        self.sections_generator.load_data(data_source)

    def generate_full_report(self, data: Dict[str, Any]) -> None:
        """
        Generate complete report in sections

        Args:
            data: Heart rate analysis data
        """
        self.load_data(data)

        print("Starting report generation...")
        print("-" * 50)

        # Part 1: Human-Readable Summary
        self.sections["Executive Summary"] = self.sections_generator.create_executive_summary()
        self.sections["Simple Explanation"] = self.sections_generator.create_simple_explanation()
        self.sections["Key Findings"] = self.sections_generator.create_key_findings()
        self.sections["Recommendations"] = self.sections_generator.create_recommendations()

        # Part 2: Technical Analysis
        self.sections["Technical Analysis"] = self.sections_generator.create_technical_analysis()
        self.sections["Trend Analysis"] = self.sections_generator.create_trend_analysis()
        self.sections["Clinical Interpretation"] = self.sections_generator.create_clinical_interpretation()
        self.sections["Actionable Recommendations"] = self.sections_generator.create_actionable_recommendations()

        print("-" * 50)
        print("Report generation complete!")

    def export_to_pdf(self, output_path: str = "heart_rate_report.pdf") -> str:
        """
        Export generated report to PDF

        Args:
            output_path: Output file path

        Returns:
            Path to generated PDF
        """
        self.pdf_exporter.load_sections(self.sections)
        return self.pdf_exporter.export_to_pdf(output_path)

    def get_section(self, section_name: str) -> str:
        """
        Get a specific generated section

        Args:
            section_name: Name of the section to retrieve

        Returns:
            Section content or empty string if not found
        """
        return self.sections.get(section_name, "")

if __name__ == "__main__":
    # Example usage with sample data
    sample_data = {
        "user_id": "user_001",
        "analysis_period": {
            "start_date": "2026-02-01",
            "end_date": "2026-02-10"
        },
        "heart_rate_data": {
            "current_bpm": 72,
            "resting_heart_rate": 68,
            "average_bpm": 75,
            "min_bpm": 62,
            "max_bpm": 95,
            "bpm_history": [68, 70, 72, 75, 78, 80, 75, 70, 68, 65]
        },
        "analysis_metrics": {
            "hrv_rmssd": 0.045,
            "stress_level": "Moderate",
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

    # Generate report
    generator = HeartRateReportGenerator()
    generator.generate_full_report(sample_data)
    generator.export_to_pdf()
